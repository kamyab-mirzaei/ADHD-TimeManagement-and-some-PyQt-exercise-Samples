import sqlite3
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "database.db"

@contextmanager
def create_connection():
    """Open a SQLite database connection and ensure it closes on exit.

        Resolves the database file path relative to this connection module
        (``PROJECT_ROOT / "database.db"``), rather than the current working
        directory. Moving or copying this file into another folder means it will
        target a different ``database.db`` file.

        Yields
        ------
        sqlite3.Connection
            An active SQLite connection to ``DB_PATH``.

        Notes
        -----
        - The connection is closed inside a ``finally`` block, which helps release
          file locks promptly on Windows.
        - Transaction commits/rollbacks are typically handled with ``with conn:``
          inside database helper functions.

        Examples
        --------
        >>> with create_connection() as conn:
        ...     cur = conn.execute("SELECT 1")
        ...     cur.fetchone()
        (1,)
        """
    conn = sqlite3.connect(database=DB_PATH)

    try:
        yield conn
    finally:
        conn.close()
