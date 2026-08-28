from fastapi import APIRouter, HTTPException

from app.database.database import get_connection

router = APIRouter()


TABLES = {
    "standard": "standards",
    "qco": "qco_entries",
    "faq": "faqs",
    "scheme": "schemes",
    "hallmarking": "hallmarking",
}


@router.get("/sources/{source_id}")
def source(source_id: str) -> dict:
    if ":" not in source_id:
        raise HTTPException(status_code=404, detail="Source not found")
    source_type, raw_id = source_id.split(":", 1)
    table = TABLES.get(source_type)
    if not table or not raw_id.isdigit():
        raise HTTPException(status_code=404, detail="Source not found")
    with get_connection() as conn:
        row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (int(raw_id),)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Source not found")
    return dict(row)


@router.get("/stats")
def stats() -> dict:
    with get_connection() as conn:
        counts = {
            "standards": conn.execute("SELECT COUNT(*) AS c FROM standards").fetchone()["c"],
            "qco_entries": conn.execute("SELECT COUNT(*) AS c FROM qco_entries").fetchone()["c"],
            "faqs": conn.execute("SELECT COUNT(*) AS c FROM faqs").fetchone()["c"],
            "schemes": conn.execute("SELECT COUNT(*) AS c FROM schemes").fetchone()["c"],
            "hallmarking": conn.execute("SELECT COUNT(*) AS c FROM hallmarking").fetchone()["c"],
            "indexed_chunks": conn.execute("SELECT COUNT(*) AS c FROM vector_chunks").fetchone()["c"],
            "cached_queries": conn.execute("SELECT COUNT(*) AS c FROM response_cache").fetchone()["c"],
            "low_confidence_queries": conn.execute("SELECT COUNT(*) AS c FROM query_events WHERE confidence IN ('LOW','NO_EVIDENCE')").fetchone()["c"],
        }
    return counts
