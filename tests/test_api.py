import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
os.environ["DATABASE_URL"] = f"sqlite:///{ROOT / 'test_bis_smartassist.db'}"
os.environ["DEMO_MODE"] = "true"
os.environ["CHROMA_PATH"] = str(ROOT / "test_chroma_db")
os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"
os.environ["USE_FLAX"] = "0"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services import chroma_service
from app.services import rag_service, retrieval_router
from app.services.retrieval_router import retrieve_evidence
from scripts.build_index import rebuild_index


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_exact_standard_lookup():
    response = client.post("/api/chat", json={"query": "What is IS 383?"})
    body = response.json()
    assert response.status_code == 200
    assert body["confidence"] == "HIGH"
    assert any(source["standard"] == "IS 383" for source in body["sources"])


def test_product_search_kettle_qco():
    response = client.post("/api/search-standard", json={"product_description": "I manufacture electric kettles for heating water"})
    body = response.json()
    assert response.status_code == 200
    assert body["intent"] in {"PRODUCT_TO_STANDARD", "CERTIFICATION", "QCO"}
    assert any(source["standard"] == "IS 302-2-15" for source in body["sources"])


def test_out_of_scope_no_llm():
    response = client.post("/api/chat", json={"query": "What is the capital of France?"})
    body = response.json()
    assert body["intent"] == "OUT_OF_SCOPE"
    assert body["confidence"] == "NO_EVIDENCE"
    assert body["sources"] == []


def test_no_evidence_fallback():
    response = client.post("/api/chat", json={"query": "Which BIS standard applies to lunar cheese polish?"})
    body = response.json()
    assert body["confidence"] in {"NO_EVIDENCE", "LOW"}
    assert "guess" in body["answer"].lower() or body["needs_clarification"]


def test_hindi_query():
    response = client.post("/api/chat", json={"query": "Hallmark wale gold ring ko asli kaise check karu?", "language": "hi"})
    body = response.json()
    assert body["language"] == "hi"
    assert body["sources"]


def test_malformed_request():
    response = client.post("/api/chat", json={"query": ""})
    assert response.status_code == 422


def test_stats_endpoint():
    response = client.get("/api/stats")
    assert response.status_code == 200
    assert response.json()["standards"] >= 1


def test_semantic_retrieval_when_chroma_available(monkeypatch):
    settings = retrieval_router.get_settings()
    original_mode = settings.retrieval_mode
    settings.retrieval_mode = "chroma"
    semantic_record = {
        "id": 99,
        "source_type": "standard",
        "standard_number": "IS 302-2-15",
        "title": "Semantic kettle standard",
        "scope": "Appliances for heating liquids.",
        "category": "Electrical appliances",
        "status": "Active",
        "year": 2009,
        "related_standards": "",
        "source_name": "DEMO DATA - REPLACE WITH VERIFIED OFFICIAL SOURCE",
        "source_url": "https://www.bis.gov.in/",
        "last_verified": "2026-08-28",
        "notes": "",
        "score": 82,
        "relevance": "Semantic match from local Chroma embedding index.",
        "retrieval_backend": "chroma",
    }
    monkeypatch.setattr(retrieval_router, "is_chroma_available", lambda: True)
    monkeypatch.setattr(retrieval_router, "semantic_retrieve", lambda query, limit=5: [semantic_record])
    results, meta = retrieve_evidence("water heating appliance", "PRODUCT_TO_STANDARD")
    settings.retrieval_mode = original_mode
    assert results[0]["retrieval_backend"] == "chroma"
    assert meta["chroma_available"] is True
    assert meta["retrieval_mode"] == "chroma"


def test_sqlite_fallback_when_chroma_unavailable(monkeypatch):
    settings = retrieval_router.get_settings()
    original_mode = settings.retrieval_mode
    settings.retrieval_mode = "hybrid"
    monkeypatch.setattr(retrieval_router, "is_chroma_available", lambda: False)
    results, meta = retrieve_evidence("electric kettle heating water", "PRODUCT_TO_STANDARD")
    settings.retrieval_mode = original_mode
    assert results
    assert meta["retrieval_mode"] == "sqlite"
    assert meta["fallback_used"] is True


def test_llm_disabled_mode():
    response = client.post("/api/chat", json={"query": "What is IS 269?"})
    body = response.json()
    assert response.status_code == 200
    assert body["metadata"]["llm_used"] is False


def test_repeated_query_cache():
    query = "Does IS 302 cover heating liquid appliances?"
    first = client.post("/api/chat", json={"query": query}).json()
    second = client.post("/api/chat", json={"query": query}).json()
    assert first["answer"] == second["answer"]
    assert second["sources"]


def test_chroma_unavailable_does_not_break_health(monkeypatch):
    monkeypatch.setattr(retrieval_router, "is_chroma_available", lambda: False)
    response = client.get("/api/health")
    assert response.status_code == 200


def test_insufficient_evidence_prevents_llm_call(monkeypatch):
    def fail_if_called(provider_name: str, api_key: str):
        raise AssertionError("LLM provider should not be requested without evidence")

    monkeypatch.setattr(rag_service, "get_llm_provider", fail_if_called)
    response = client.post("/api/chat", json={"query": "Which BIS standard applies to lunar cheese polish?"})
    body = response.json()
    assert body["confidence"] in {"NO_EVIDENCE", "LOW"}
    assert body["confidence"] == "NO_EVIDENCE" or body["needs_clarification"]


def test_embedding_model_initialization():
    if not chroma_service.is_chroma_available():
        pytest.skip("Local Chroma embedding stack unavailable")
    assert chroma_service._embedding_model() is not None


def test_chroma_index_creation_and_metadata_preservation():
    if not chroma_service.is_chroma_available():
        pytest.skip("Local Chroma embedding stack unavailable")
    sqlite_chunks = rebuild_index()
    chroma_chunks = chroma_service.rebuild_chroma_index()
    assert sqlite_chunks >= 1
    assert chroma_chunks == sqlite_chunks
    results = chroma_service.semantic_retrieve("appliance used to boil water", limit=3)
    assert results
    first = results[0]
    assert first["source_type"]
    assert first["id"]
    assert "title" in first or "qco_title" in first or "question" in first
    assert "source_url" in first
    assert "last_verified" in first


def test_real_semantic_retrieval_returns_evidence():
    if not chroma_service.is_chroma_available():
        pytest.skip("Local Chroma embedding stack unavailable")
    rebuild_index()
    chroma_service.rebuild_chroma_index()
    results = chroma_service.semantic_retrieve("jewellery purity unique id verification", limit=5)
    assert results
    assert any(item["source_type"] in {"hallmarking", "faq"} for item in results)


def test_real_hybrid_retrieval_combines_sqlite_and_chroma():
    if not chroma_service.is_chroma_available():
        pytest.skip("Local Chroma embedding stack unavailable")
    rebuild_index()
    chroma_service.rebuild_chroma_index()
    settings = retrieval_router.get_settings()
    original_mode = settings.retrieval_mode
    settings.retrieval_mode = "hybrid"
    results, meta = retrieve_evidence("device for boiling water at home", "PRODUCT_TO_STANDARD", limit=5)
    settings.retrieval_mode = original_mode
    assert results
    assert meta["chroma_available"] is True
    assert meta["chroma_results"] >= 1


def test_sqlite_only_mode_ignores_available_chroma():
    settings = retrieval_router.get_settings()
    original_mode = settings.retrieval_mode
    settings.retrieval_mode = "sqlite"
    results, meta = retrieve_evidence("electric kettle heating water", "PRODUCT_TO_STANDARD", limit=5)
    settings.retrieval_mode = original_mode
    assert results
    assert meta["retrieval_mode"] == "sqlite"
    assert meta["chroma_results"] == 0
