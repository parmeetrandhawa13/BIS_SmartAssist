import sqlite3
from pathlib import Path
from typing import Iterable

from app.config import get_settings


SCHEMA_STATEMENTS: Iterable[str] = (
    """
    CREATE TABLE IF NOT EXISTS standards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        standard_number TEXT NOT NULL UNIQUE,
        title TEXT NOT NULL,
        scope TEXT NOT NULL,
        category TEXT NOT NULL,
        status TEXT NOT NULL,
        year INTEGER,
        related_standards TEXT,
        source_name TEXT NOT NULL,
        source_url TEXT,
        last_verified TEXT NOT NULL,
        notes TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS qco_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_category TEXT NOT NULL,
        product_description TEXT NOT NULL,
        standard_number TEXT,
        qco_title TEXT NOT NULL,
        issuing_authority TEXT NOT NULL,
        mandatory TEXT NOT NULL,
        effective_date TEXT,
        source_url TEXT,
        last_verified TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS faqs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        category TEXT NOT NULL,
        source_name TEXT NOT NULL,
        source_url TEXT,
        last_verified TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS schemes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_name TEXT NOT NULL,
        description TEXT NOT NULL,
        eligibility TEXT,
        process TEXT,
        source_url TEXT,
        last_verified TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS hallmarking (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic TEXT NOT NULL,
        content TEXT NOT NULL,
        source_url TEXT,
        last_verified TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS response_cache (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        normalized_query TEXT NOT NULL UNIQUE,
        response_json TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS query_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        normalized_query TEXT NOT NULL,
        intent TEXT NOT NULL,
        confidence TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS vector_chunks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_type TEXT NOT NULL,
        source_id INTEGER NOT NULL,
        chunk_text TEXT NOT NULL,
        standard_number TEXT,
        title TEXT,
        source_url TEXT,
        last_verified TEXT NOT NULL
    )
    """,
)


def get_connection() -> sqlite3.Connection:
    settings = get_settings()
    db_path = settings.database_path
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        for statement in SCHEMA_STATEMENTS:
            conn.execute(statement)
        conn.commit()
