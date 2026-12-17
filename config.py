import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "nutricare.db"


class Config:
    SECRET_KEY = os.environ.get("NUTRICARE_SECRET_KEY", "nutricare-local-prototype-dev-key")
    DATABASE = str(DATABASE_PATH)
    JSON_AS_ASCII = False
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max for backup JSON restore
