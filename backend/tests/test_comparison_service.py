from app.services.comparison_service import ComparisonService


def test_comparison_service():
    svc = ComparisonService()
    chunks_a = [{"id": "ca1", "section_title": "Termination", "content": "30 days notice required.", "page_number": 1}]
    chunks_b = [{"id": "cb1", "section_title": "Termination", "content": "60 days notice required.", "page_number": 1}]

    res = svc.compare_documents("doc_a", "SLA 2025", chunks_a, "doc_b", "SLA 2026", chunks_b)

    assert res.similarity_score <= 1.0
    assert len(res.comparisons) > 0
    assert res.comparisons[0].status == "DIFFERENCE"
