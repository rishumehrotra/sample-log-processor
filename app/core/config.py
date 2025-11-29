import os
from pathlib import Path

from dotenv import load_dotenv

# Base paths
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Load env files (.env.local first, then .env)
for fname in (".env.local", ".env"):
    path = BASE_DIR / fname
    if path.exists():
        load_dotenv(path, override=False)

# Model & DB config
OPENAI_MODEL_ID = os.getenv("TRAINING_MODEL_ID", "gpt-4o-mini")

DB_URL = os.getenv(
    "TRAINING_DB_URL",
    f"sqlite:///{(DATA_DIR / 'training.db').as_posix()}",
)

MEMORY_DB_FILE = os.getenv(
    "TRAINING_MEMORY_DB_FILE",
    (DATA_DIR / "memory.db").as_posix(),
)

SESSIONS_DB_FILE = os.getenv(
    "TRAINING_SESSIONS_DB_FILE",
    (DATA_DIR / "sessions.db").as_posix(),
)