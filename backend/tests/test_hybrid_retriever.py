from app.retrieval.hybrid_retriever import HybridRetriever


def test_hybrid_retriever_rrf():
    retriever = HybridRetriever()
    records = [
        {"id": "c1", "document_id": "d1", "content": "Annual leave policy rules", "vector_data": [1.0, 0.0]},
        {"id": "c2", "document_id": "d2", "content": "SLA contract availability", "vector_data": [0.0, 1.0]},
    ]
    results = retriever.retrieve("annual leave", records, top_k=1)
    assert len(results) == 1
    assert results[0]["id"] == "c1"
