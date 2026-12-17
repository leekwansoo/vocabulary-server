from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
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
