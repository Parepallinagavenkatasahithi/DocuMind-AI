from app.models.document import DocumentFileType
from app.services.comparison_service import ComparisonService


def test_comparison_service():
    svc = ComparisonService()
    chunks_a = [
        {
            "id": "ca1",
            "section_title": "Termination",
            "content": "30 days notice required.",
            "page_number": 1,
        }
    ]
    chunks_b = [
        {
            "id": "cb1",
            "section_title": "Termination",
            "content": "60 days notice required.",
            "page_number": 1,
        }
    ]

    res = svc.compare_documents("doc_a", "SLA 2025", chunks_a, "doc_b", "SLA 2026", chunks_b)
    assert res.similarity_score == 0.0
    assert len(res.comparisons) == 1
    assert res.comparisons[0].status == "DIFFERENCE"


def test_comparison_detects_diff_after_100_chars_and_preserves_file_types():
    prefix = "A" * 120
    svc = ComparisonService()
    res = svc.compare_documents(
        "doc_a",
        "Policy A",
        [{"id": "a1", "section_title": "Scope", "content": f"{prefix} v1", "page_number": 1}],
        "doc_b",
        "Policy B",
        [{"id": "b1", "section_title": "Scope", "content": f"{prefix} v2", "page_number": 2}],
        doc_a_file_type=DocumentFileType.DOCX,
        doc_b_file_type=DocumentFileType.TXT,
    )
    assert res.comparisons[0].status == "DIFFERENCE"
    assert res.comparisons[0].citation_a.document_type == DocumentFileType.DOCX
    assert res.comparisons[0].citation_b.document_type == DocumentFileType.TXT


def test_comparison_preserves_order_all_sections_and_merges_chunks():
    chunks_a = [
        {
            "id": f"a{i}",
            "section_title": f"Section {i}",
            "content": f"Content {i}",
            "page_number": 1,
        }
        for i in range(1, 11)
    ]
    chunks_a.append(
        {"id": "a1b", "section_title": "Section 1", "content": "Extra clause.", "page_number": 1}
    )
    chunks_b = [
        {
            "id": f"b{i}",
            "section_title": f"Section {i}",
            "content": f"Content {i}",
            "page_number": 1,
        }
        for i in range(1, 11)
    ]
    chunks_b.append(
        {"id": "b11", "section_title": "Section 11", "content": "New clause.", "page_number": 2}
    )

    svc = ComparisonService()
    res = svc.compare_documents("a", "Doc A", chunks_a, "b", "Doc B", chunks_b)
    assert [c.topic for c in res.comparisons] == [f"Section {i}" for i in range(1, 12)]
    assert res.comparisons[0].status == "DIFFERENCE"
    assert "Extra clause." in res.comparisons[0].doc_a_content
    assert res.comparisons[-1].status == "ADDED"
