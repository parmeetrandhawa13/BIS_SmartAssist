import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.database.database import get_connection, init_db
from app.config import get_settings
from app.database.seed import seed_demo_data
from app.services.chroma_service import rebuild_chroma_index


def rebuild_index() -> int:
    init_db()
    with get_connection() as conn:
        record_count = conn.execute("SELECT COUNT(*) AS c FROM standards").fetchone()["c"]
    if get_settings().demo_mode and record_count == 0:
        seed_demo_data()
    chunks: list[tuple] = []
    with get_connection() as conn:
        conn.execute("DELETE FROM vector_chunks")
        for row in conn.execute("SELECT * FROM standards").fetchall():
            chunks.append(("standard", row["id"], f"{row['standard_number']} {row['title']} {row['scope']} Category: {row['category']}", row["standard_number"], row["title"], row["source_url"], row["last_verified"]))
        for row in conn.execute("SELECT * FROM qco_entries").fetchall():
            chunks.append(("qco", row["id"], f"{row['product_category']} {row['product_description']} {row['qco_title']} Mandatory: {row['mandatory']} Standard: {row['standard_number']}", row["standard_number"], row["qco_title"], row["source_url"], row["last_verified"]))
        for row in conn.execute("SELECT * FROM faqs").fetchall():
            chunks.append(("faq", row["id"], f"{row['question']} {row['answer']}", None, row["question"], row["source_url"], row["last_verified"]))
        for row in conn.execute("SELECT * FROM schemes").fetchall():
            chunks.append(("scheme", row["id"], f"{row['scheme_name']} {row['description']} {row['eligibility']} {row['process']}", None, row["scheme_name"], row["source_url"], row["last_verified"]))
        for row in conn.execute("SELECT * FROM hallmarking").fetchall():
            chunks.append(("hallmarking", row["id"], f"{row['topic']} {row['content']}", None, row["topic"], row["source_url"], row["last_verified"]))
        conn.executemany(
            """
            INSERT INTO vector_chunks (source_type, source_id, chunk_text, standard_number, title, source_url, last_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            chunks,
        )
        conn.commit()
    return len(chunks)


if __name__ == "__main__":
    sqlite_chunks = rebuild_index()
    chroma_chunks = rebuild_chroma_index()
    print(f"Indexed {sqlite_chunks} SQLite chunks.")
    if chroma_chunks:
        print(f"Indexed {chroma_chunks} Chroma chunks.")
    else:
        print("Chroma index skipped because the local embedding stack is unavailable.")
