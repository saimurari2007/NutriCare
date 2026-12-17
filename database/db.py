import sqlite3
from pathlib import Path
from flask import current_app, g


SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_db():
    """Return a per-request SQLite connection with Row factory and foreign keys enabled."""
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


def close_db(e=None):
    """Close the per-request database connection if opened."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(seed_if_empty=True):
    """Initialize schema and optionally populate fictional demonstration records on first run."""
    db = get_db()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        db.executescript(f.read())
    db.commit()

    if seed_if_empty:
        from database.seed import seed_demo_data_if_empty
        seed_demo_data_if_empty(db)
