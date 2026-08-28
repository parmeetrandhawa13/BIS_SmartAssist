from app.config import get_settings
from app.services.chroma_service import is_chroma_available, semantic_retrieve
from app.services.retrieval_service import sqlite_hybrid_retrieve


def _rank(results: list[dict], limit: int) -> list[dict]:
    deduped: dict[str, dict] = {}
    for item in results:
        key = f"{item['source_type']}:{item['id']}"
        if key not in deduped or item.get("score", 0) > deduped[key].get("score", 0):
            deduped[key] = item
    return sorted(deduped.values(), key=lambda item: item.get("score", 0), reverse=True)[:limit]


class RetrievalRouter:
    def __init__(self) -> None:
        self.settings = get_settings()

    def retrieve(self, query: str, intent: str, limit: int = 5) -> tuple[list[dict], dict]:
        mode = self.settings.retrieval_mode.lower()
        sqlite_results = sqlite_hybrid_retrieve(query, intent, limit=limit)
        chroma_available = mode != "sqlite" and is_chroma_available()

        if mode == "sqlite" or not chroma_available:
            return sqlite_results, {
                "retrieval_mode": "sqlite",
                "sqlite_results": len(sqlite_results),
                "chroma_available": chroma_available,
                "chroma_results": 0,
                "fallback_used": mode != "sqlite",
            }

        chroma_results = semantic_retrieve(query, limit=limit)
        if mode == "chroma":
            ranked = _rank(chroma_results, limit)
        else:
            ranked = _rank(sqlite_results + chroma_results, limit)
        if not ranked:
            ranked = sqlite_results
        return ranked, {
            "retrieval_mode": mode if ranked != sqlite_results else "sqlite",
            "sqlite_results": len(sqlite_results),
            "chroma_available": chroma_available,
            "chroma_results": len(chroma_results),
            "fallback_used": not bool(chroma_results),
        }


def retrieve_evidence(query: str, intent: str, limit: int = 5) -> tuple[list[dict], dict]:
    return RetrievalRouter().retrieve(query, intent, limit)
