import base64
import binascii
import json
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from media_function import initialize_media_directory, initialize_audio_directory
from utils.word_functions import (
    load_word_pools, 
    create_audio_file, 
    cleanup_audio_file,
    DEFAULT_CATEGORIES,
    DEFAULT_VOCABULARY_FILE,
    LEVEL_DESCRIPTIONS,
    SPEED_OPTIONS,
    SPEED_LABELS
)

from utils.json_manager import (
    delete_word_from_json,
    load_vocabulary_with_expressions,
    load_vocabulary_from_file,
    load_learned_words,
    save_word_pools_to_file,
    save_learned_words_to_file,
    save_to_learned,
    save_to_mailed,
    save_mailed_words_to_file,
    load_mailed_words,
    delete_word_from_file,
    update_word_audio,
)
from word_widget import create_word_widget, get_difficulty

# Initialize directories
initialize_media_directory()
initialize_audio_directory()
PROJECT_ROOT = Path(__file__).resolve().parent

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/media", StaticFiles(directory=PROJECT_ROOT / "media"), name="media")
app.mount("/audio", StaticFiles(directory=PROJECT_ROOT / "audio"), name="audio")


@app.get("/")
async def root():
    return FileResponse(PROJECT_ROOT / "index.html")


@app.get("/add_word")
async def add_word_page():
    return FileResponse(PROJECT_ROOT / "add_word.html")


class MediaUpload(BaseModel):
    name: str
    content: str


class WordSubmission(BaseModel):
    word: str
    meaning: str
    expressions: list[str] = []
    phrase: str = ""
    media: str = ""
    category: Literal["general", "science", "business", "literature", "travel", "history", "geography", "health"] = "general"
    difficulty: Literal[1, 2, 3] = 1
    original_level: Literal[1, 2, 3] | None = None
    upload: MediaUpload | None = None


@app.post("/add_word")
def add_word(submission: WordSubmission):
    level = submission.original_level or submission.difficulty
    path = PROJECT_ROOT / f"level{level}.json"
    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    entry = {
        "word": submission.word,
        "meaning": submission.meaning,
        "expressions": [expression.strip() for expression in submission.expressions if expression.strip()],
        "phrase": submission.phrase,
        "media": submission.media,
    }

    if submission.original_level is not None:
        found = False
        for entries in data.values():
            if isinstance(entries, list):
                for index, existing in enumerate(entries):
                    if existing.get("word", "").lower() == submission.word.lower():
                        entries[index] = entry
                        found = True
                        break
            if found:
                break
        if not found:
            raise HTTPException(status_code=404, detail="Word not found in the original level.")
    else:
        data.setdefault(submission.category, []).append(entry)

    if submission.upload is not None:
        name = submission.upload.name
        if (not name or name in (".", "..") or "/" in name or "\\" in name
                or ":" in name or Path(name).suffix.lower() not in (".mp4", ".jpg", ".wav")):
            raise HTTPException(status_code=400, detail="Invalid media filename or file type.")
        try:
            content = base64.b64decode(submission.upload.content, validate=True)
        except (binascii.Error, ValueError):
            raise HTTPException(status_code=400, detail="Invalid media file data.")
        (PROJECT_ROOT / "media" / name).write_bytes(content)

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    return {"message": f"Word '{submission.word}' {'updated' if submission.original_level else 'added'} successfully."}


@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/get_all_words/{level}")
async def get_all_words(level: Literal["1", "2", "3", "learned", "mailed"]):
    if level == "learned":
        words = load_learned_words(str(PROJECT_ROOT / "learned.json"))
    elif level == "mailed":
        words = load_mailed_words(str(PROJECT_ROOT / "mailed.json"))
    else:
        words = load_vocabulary_with_expressions(level)
    print(f"Loaded {len(words)} words for level {level}")
    return {"words": words}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
