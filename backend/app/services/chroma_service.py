from functools import lru_cache
import os
from pathlib import Path

from app.config import get_settings
from app.database.database import get_connection
from app.services.retrieval_service import get_source_record

COLLECTION_NAME = "bis_smartassist"

os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")


def _load_optional_stack():
    try:
        import chromadb
        from sentence_transformers import SentenceTransformer
    except Exception:
        return None, None
    return chromadb, SentenceTransformer


@lru_cache(maxsize=1)
def _embedding_model():
    _, sentence_transformer = _load_optional_stack()
    if sentence_transformer is None:
        return None
    try:
        return sentence_transformer(get_settings().embedding_model)
    except Exception:
        return None


def is_chroma_available() -> bool:
    chromadb, _ = _load_optional_stack()
    return chromadb is not None and _embedding_model() is not None


def _collection(reset: bool = False):
    chromadb, _ = _load_optional_stack()
    model = _embedding_model()
    if chromadb is None or model is None:
        return None, None
    settings = get_settings()
    path = Path(settings.chroma_path)
    if not path.is_absolute():
        path = Path(__file__).resolve().parents[3] / path
    path.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(path))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    return client.get_or_create_collection(name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}), model


def rebuild_chroma_index() -> int:
    collection, model = _collection(reset=True)
    if collection is None or model is None:
        return 0
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM vector_chunks").fetchall()
    if not rows:
        return 0
    ids = [f"{row['source_type']}:{row['source_id']}" for row in rows]
    documents = [row["chunk_text"] for row in rows]
    metadatas = [
        {
            "source_type": row["source_type"],
            "source_id": row["source_id"],
            "standard_number": row["standard_number"] or "",
            "title": row["title"] or "",
            "source_url": row["source_url"] or "",
            "last_verified": row["last_verified"],
        }
        for row in rows
    ]
    embeddings = model.encode(documents, normalize_embeddings=True).tolist()
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
    return len(ids)


def semantic_retrieve(query: str, limit: int = 5) -> list[dict]:
    collection, model = _collection()
    if collection is None or model is None:
        return []
    try:
        embedding = model.encode([query], normalize_embeddings=True).tolist()[0]
        result = collection.query(query_embeddings=[embedding], n_results=limit)
    except Exception:
        return []

    metadatas = result.get("metadatas", [[]])[0] or []
    distances = result.get("distances", [[]])[0] or []
    documents = result.get("documents", [[]])[0] or []
    records: list[dict] = []
    for index, metadata in enumerate(metadatas):
        distance = float(distances[index]) if index < len(distances) else 1.0
        score = max(0.0, min(85.0, 82.0 * (1.0 - distance)))
        source_type = str(metadata.get("source_type"))
        source_id = int(metadata.get("source_id"))
        relevance = "Semantic match from local Chroma embedding index."
        if index < len(documents) and documents[index]:
            relevance = f"{relevance} Chunk: {str(documents[index])[:180]}"
        record = get_source_record(source_type, source_id, score, relevance)
        if record:
            if not record.get("title") and metadata.get("title"):
                record["title"] = metadata["title"]
            record["retrieval_backend"] = "chroma"
            records.append(record)
    return records
