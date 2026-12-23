from app.retrieval.keyword_search import KeywordSearchEngine, tokenize


def test_tokenize_filters_stopwords_with_fallback():
    assert tokenize("What is the annual leave policy?") == ["annual", "leave", "policy"]
    assert tokenize("to be or not") == ["to", "be", "or", "not"]
    assert "sla-2026" in tokenize("See SLA-2026 terms")


def test_bm25_single_doc_and_stopword_query():
    eng = KeywordSearchEngine()
    docs = [{"id": "c1", "content": "Annual leave is 24 days for employees."}]
    res = eng.search("what is the annual leave", docs, top_k=5)
    assert len(res) == 1
    assert res[0][0]["id"] == "c1"
    assert set(res[0][2]) == {"annual", "leave"}
