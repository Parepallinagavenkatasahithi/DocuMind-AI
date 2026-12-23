from app.core.config import settings
from app.retrieval.hybrid_retriever import HybridRetriever


def test_hybrid_retriever_uses_settings_defaults(monkeypatch):
    monkeypatch.setattr(settings, "VECTOR_TOP_K", 1)
    monkeypatch.setattr(settings, "HYBRID_SEARCH_WEIGHT", 0.0)
    retriever = HybridRetriever()
    records = [
        {"id": "c1", "document_id": "d1", "content": "Annual leave policy rules"},
        {"id": "c2", "document_id": "d2", "content": "Annual leave carry over"},
    ]
    results = retriever.retrieve("annual leave", records)
    assert len(results) == 1
