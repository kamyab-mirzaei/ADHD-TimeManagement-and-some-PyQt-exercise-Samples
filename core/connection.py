import sqlite3
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "database.db"

@contextmanager
def create_connection():
    conn = sqlite3.connect(database=DB_PATH)

    try:
        yield conn
    finally:
        conn.close()
