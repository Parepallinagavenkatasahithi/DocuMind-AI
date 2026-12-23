import pytest

from app.retrieval.embeddings.provider import get_embedding_provider
from app.retrieval.hybrid_retriever import HybridRetriever


def test_hybrid_retriever_rrf_normalized_and_threshold():
    retriever = HybridRetriever()
    emb = get_embedding_provider()
    records = [
        {
            "id": "c1",
            "document_id": "d1",
            "content": "Annual leave policy rules",
            "vector_data": emb.embed_text("Annual leave policy rules"),
        },
        {
            "id": "c2",
            "document_id": "d2",
            "content": "SLA contract availability",
            "vector_data": emb.embed_text("SLA contract availability"),
        },
    ]
    results = retriever.retrieve("annual leave", records, top_k=2, min_score=0.1)
    assert len(results) >= 1
    assert results[0]["id"] == "c1"
    assert 0.1 <= results[0]["normalized_score"] <= 1.0

    # Strict threshold filters everything
    assert retriever.retrieve("annual leave", records, top_k=2, min_score=1.1) == []


def test_hybrid_retriever_validates_weight():
    with pytest.raises(ValueError):
        HybridRetriever().retrieve("q", [{"id": "1", "content": "x"}], vector_weight=1.5)
