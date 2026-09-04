from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.embeddings.provider import get_embedding_provider


def test_hybrid_retriever_rrf():
    retriever = HybridRetriever()
    emb = get_embedding_provider()
    vec1 = emb.embed_text("Annual leave policy rules")
    vec2 = emb.embed_text("SLA contract availability")

    records = [
        {"id": "c1", "document_id": "d1", "content": "Annual leave policy rules", "vector_data": vec1},
        {"id": "c2", "document_id": "d2", "content": "SLA contract availability", "vector_data": vec2},
    ]
    results = retriever.retrieve("annual leave", records, top_k=1)
    assert len(results) == 1
    assert results[0]["id"] == "c1"
