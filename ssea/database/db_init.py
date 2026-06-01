"""Database initialization and connection helpers."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from ssea.config import get_settings

SCHEMA_PATH = Path(__file__).with_name("ssea_schema.sql")


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or get_settings().db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: Path | None = None) -> Path:
    path = db_path or get_settings().db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection(path) as conn:
        conn.executescript(schema_sql)
        conn.commit()
    return path


if __name__ == "__main__":
    created = init_db()
    print(f"Database initialized at {created}")
