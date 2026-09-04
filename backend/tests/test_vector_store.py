from app.retrieval.vector_store import VectorStore, cosine_similarity


def test_cosine_similarity():
    sim = cosine_similarity([1.0, 0.0], [1.0, 0.0])
    assert abs(sim - 1.0) < 1e-5

    sim_ortho = cosine_similarity([1.0, 0.0], [0.0, 1.0])
    assert abs(sim_ortho - 0.0) < 1e-5


def test_vector_store_search():
    vs = VectorStore()
    records = [
        {"id": "c1", "vector_data": [1.0, 0.0, 0.0]},
        {"id": "c2", "vector_data": [0.0, 1.0, 0.0]},
    ]
    results = vs.search([1.0, 0.0, 0.0], records, top_k=1)
    assert len(results) == 1
    assert results[0][0]["id"] == "c1"
