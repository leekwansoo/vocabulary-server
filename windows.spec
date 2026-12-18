from pathlib import Path

from PyInstaller.building.build_main import Analysis, COLLECT, EXE, PYZ
from PyInstaller.utils.hooks import collect_all, collect_submodules


root = Path(SPECPATH)
datas = []
binaries = []
hiddenimports = []

for package in ("streamlit", "fastapi", "uvicorn", "pydantic", "starlette", "pyttsx3"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

hiddenimports += [
    "main",
    "word_widget",
    "streamlit_word_widget",
    "video_play",
    "utils.word_functions",
    "utils.json_manager",
    "utils.validation",
    "utils.subscriber_handler",
    "utils.select_words",
    "database.subscriber_db",
]
hiddenimports += collect_submodules("utils")
hiddenimports += collect_submodules("database")

for filename in (
    "learned.json",
    "level1.json",
    "level2.json",
    "level3.json",
    "mailed.json",
    "selected_level1.json",
    "selected_level2.json",
    "selected_level3.json",
    "seq_state.json",
    "word_pools.json",
    "vocabulary.txt",
    "app.py",
    "index.html",
    "add_word.html",
):
    path = root / filename
    if path.is_file():
        datas.append((str(path), str(path.relative_to(root).parent)))

for pattern in (
    "css/**/*",
    "pages/**/*.py",
    "media/**/*",
    "audio/**/*",
    "word/**/*",
):
    for path in root.glob(pattern):
        if path.is_file():
            datas.append((str(path), str(path.relative_to(root).parent)))

a = Analysis(
    [str(root / "launcher.py")],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="DailyVocabulary",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    contents_directory=".",
)
COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    name="DailyVocabulary",
)
