from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"

# Audio directories
AUDIO_DIR = STORAGE_DIR / "audio"
SESSIONS_DIR = STORAGE_DIR / "sessions"

# Database configuration
DATABASE_PATH = STORAGE_DIR / "ekho.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"