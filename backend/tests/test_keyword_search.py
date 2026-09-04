from app.retrieval.keyword_search import KeywordSearchEngine


def test_bm25_keyword_search():
    engine = KeywordSearchEngine()
    records = [
        {"id": "c1", "content": "Annual leave policy allows 24 days vacation."},
        {"id": "c2", "content": "Financial quarterly earnings report for Q1."},
    ]
    results = engine.search("annual leave vacation", records, top_k=1)
    assert len(results) == 1
    assert results[0][0]["id"] == "c1"
    assert "annual" in results[0][2]
