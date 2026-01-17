import os
import sqlite3
from typing import Optional, Dict, Any


DEFAULT_DB_PATH = os.path.join("data", "reddit.db")


def _ensure_data_dir(db_path: str) -> None:
    data_dir = os.path.dirname(db_path)
    if data_dir and not os.path.exists(data_dir):
        os.makedirs(data_dir, exist_ok=True)


def connect(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    _ensure_data_dir(db_path)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS submissions (
            id TEXT PRIMARY KEY,
            subreddit TEXT NOT NULL,
            created_utc INTEGER NOT NULL,
            title TEXT,
            selftext TEXT,
            url TEXT,
            author TEXT
        );
        """
    )
    conn.commit()


def upsert_submission(conn: sqlite3.Connection, row: Dict[str, Any]) -> bool:
    """
    Inserts a submission if it doesn't exist.
    Returns True if inserted, False if already present.
    """
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM submissions WHERE id = ? LIMIT 1;", (row["id"],))
    exists = cur.fetchone() is not None
    if exists:
        return False

    cur.execute(
        """
        INSERT INTO submissions (id, subreddit, created_utc, title, selftext, url, author)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        (
            row["id"],
            row["subreddit"],
            row["created_utc"],
            row.get("title"),
            row.get("selftext"),
            row.get("url"),
            row.get("author"),
        ),
    )
    conn.commit()
    return True
