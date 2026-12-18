# Daily Vocabulary Server

## FastAPI page

Run `uvicorn main:app --host 127.0.0.1 --port 8000` from the project
environment and open <http://127.0.0.1:8000/> to browse and search vocabulary.
Select a level, learned words, or mailed words. Use **Add a word** to add
a word or **Edit word** on a level's word card to edit it. As in the
Streamlit editor, edits stay in the original level and category. Media uploads
accept MP4, JPG, and WAV files and replace any existing file with the same name.
Other actions remain available in the Streamlit app.
Use **Play phrase** and the phrase speed selector to practice listening.
Playback requires a browser with a locally installed English speech voice.
The vocabulary API remains available at `/get_all_words/{level}` and its
health check at `/health`.

The Streamlit word-card renderer is in `streamlit_word_widget.py`; shared
widget logic in `word_widget.py` does not depend on Streamlit.

## Build for Windows

Build on Windows with Python 3.13 and [uv](https://docs.astral.sh/uv/):

```powershell
uv sync --dev
uv run pyinstaller --clean --noconfirm windows.spec
```

Distribute the complete `dist\DailyVocabulary` folder. Run
`dist\DailyVocabulary\DailyVocabulary.exe` to start both services:

- Streamlit: <http://localhost:8501>
- FastAPI: <http://127.0.0.1:8000> (`/health` for a health check)

Set `VOCAB_API_PORT` before launching if port 8000 is already in use.

The vocabulary, CSS, audio, media, and page files are included alongside the
executable. Keep the entire folder together and extract it to a user-writable
location so the app can read and update its data. `.env` and subscriber
databases are not bundled; provide any local configuration separately.

See [WINDOWS_EXECUTABLE_GUIDE.md](WINDOWS_EXECUTABLE_GUIDE.md) for detailed
build, launch, configuration, and troubleshooting instructions.