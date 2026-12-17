# Windows Executable Guide

This project packages the Streamlit vocabulary app (`app.py`) and FastAPI app
(`main.py`) into a Windows distribution. The launcher starts both services:
Streamlit on port 8501 and FastAPI on port 8000.

## Requirements for building

- Windows 64-bit. PyInstaller builds for the operating system where it runs, so
  build the Windows distribution on Windows.
- Python 3.13, as specified by `.python-version` and `pyproject.toml`.
- [uv](https://docs.astral.sh/uv/) installed and available in PowerShell.

The target computer does **not** need Python installed; the packaged Python
runtime and dependencies are included.

## Build the executable

Open PowerShell in the project directory and run:

```powershell
uv sync --dev
uv run pyinstaller --clean --noconfirm windows.spec
```

`uv sync --dev` installs the project dependencies and the PyInstaller build
dependency declared in `pyproject.toml`. `windows.spec` tells PyInstaller to:

- Bundle the launcher, Streamlit, FastAPI, Uvicorn, and their runtime
  dependencies.
- Include the app script, Streamlit pages, CSS, vocabulary files, audio, and
  media assets.
- Build an **onedir** distribution so the app's data files remain available
  beside the executable and can be updated while the app runs.

After a successful build, the executable is:

```text
dist\DailyVocabulary\DailyVocabulary.exe
```

`build\` contains intermediate build files. `dist\DailyVocabulary\` is the
finished distribution. Keep and distribute the **entire folder**; the `.exe`
alone will not run because it relies on the bundled runtime, libraries, and
assets in that folder. The folder can be large, especially because it contains
the project's media files.

## Run the application

1. Copy or extract the complete `dist\DailyVocabulary` folder to a
   user-writable location. Avoid protected locations such as `Program Files`,
   because the app updates vocabulary data.
2. Double-click `DailyVocabulary.exe`. A console window stays open while the
   services are running, and the Streamlit app opens in a browser.
3. Use:
   - Streamlit: <http://localhost:8501>
   - FastAPI health check: <http://127.0.0.1:8000/health>
   - FastAPI interactive docs: <http://127.0.0.1:8000/docs>
4. Press **Ctrl+C** in the console window to stop both services.

Both servers bind to the local computer only; they are not exposed to other
computers on the network.

### Change ports

If a default port is already in use, set environment variables before launching
the executable. For example:

```powershell
$env:VOCAB_API_PORT = "8010"
$env:STREAMLIT_SERVER_PORT = "8502"
.\dist\DailyVocabulary\DailyVocabulary.exe
```

The FastAPI URL will then use port 8010, and Streamlit will use port 8502.

## Data and configuration

The build includes vocabulary JSON files and app assets. Changes made while
using the app are saved in the distribution folder, so keep that folder intact
between runs and back it up before replacing it with a new build.

`.env` and `subscribers.db` are intentionally not bundled. If your deployment
needs them, place the appropriate configuration or database in the distribution
folder and protect it as sensitive data. Review the included `learned.json`,
`mailed.json`, and selected vocabulary files before sharing a build, since they
may contain your current project data.

## Troubleshooting

- **A service does not start:** Check that ports 8501 and 8000 (or your chosen
  alternatives) are available. Startup errors are printed in the console.
- **Files or assets are missing:** Confirm you copied the complete
  `dist\DailyVocabulary` folder, not only the executable.
- **The app cannot save changes:** Move the folder to a user-writable location.
- **You changed source code or dependencies:** Rebuild with the commands above
  and distribute the newly generated folder.
