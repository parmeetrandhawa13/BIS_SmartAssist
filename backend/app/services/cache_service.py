import json
import re
from app.database.database import get_connection


def normalize_query(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s\-\u0900-\u097f]", " ", text)
    return re.sub(r"\s+", " ", text)


def get_cached_response(normalized_query: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT response_json FROM response_cache WHERE normalized_query = ?", (normalized_query,)).fetchone()
    return json.loads(row["response_json"]) if row else None


def set_cached_response(normalized_query: str, response: dict) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO response_cache (normalized_query, response_json) VALUES (?, ?)",
            (normalized_query, json.dumps(response, ensure_ascii=False)),
        )
        conn.commit()


def record_query(normalized_query: str, intent: str, confidence: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO query_events (normalized_query, intent, confidence) VALUES (?, ?, ?)",
            (normalized_query, intent, confidence),
        )
        conn.commit()
