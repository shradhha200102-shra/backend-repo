"""Database connection helpers."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from dotenv import load_dotenv

load_dotenv()


def use_sqlite() -> bool:
    return os.getenv("USE_SQLITE", "").lower() in {"1", "true", "yes"}


def sqlite_path() -> Path:
    return Path(os.getenv("SQLITE_PATH", "local.db"))


def get_database_url() -> str:
    if use_sqlite():
        return f"sqlite:///{sqlite_path()}"
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set. For local dev, set USE_SQLITE=1 in .env"
        )
    # Render/Heroku sometimes provide postgres://; psycopg expects postgresql://
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection | object]:
    if use_sqlite():
        conn = sqlite3.connect(sqlite_path())
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
    else:
        import psycopg

        with psycopg.connect(get_database_url()) as conn:
            yield conn
