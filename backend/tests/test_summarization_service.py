from app.services.summarization_service import SummarizationService
from app.models.document import DocumentFileType


def test_summarization_service():
    svc = SummarizationService()
    chunks = [
        {"id": "c1", "content": "Section 1: Annual Leave policy details 24 days leave.", "page_number": 1, "section_title": "Leave"}
    ]
    res = svc.summarize_document("doc_1", "Employee Handbook", DocumentFileType.PDF, chunks)

    assert "Employee Handbook" in res.executive_summary
    assert len(res.key_points) > 0
    assert len(res.citations) > 0
