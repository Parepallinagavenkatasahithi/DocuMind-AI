from app.models.document import DocumentFileType
from app.services.summarization_service import SummarizationService


def test_summarization_service():
    svc = SummarizationService()
    chunks = [
        {
            "id": "c1",
            "content": "Section 1: Annual Leave policy details 24 days leave.",
            "page_number": 1,
            "section_title": "Leave",
        }
    ]
    res = svc.summarize_document("doc_1", "Employee Handbook", DocumentFileType.PDF, chunks)
    assert "Employee Handbook" in res.executive_summary
    assert len(res.key_points) == 1
    assert len(res.citations) == 1
    assert all(e["name"] != "Workspace Org" for e in res.important_entities)


def test_summarization_empty_chunks():
    svc = SummarizationService()
    res = svc.summarize_document("doc_empty", "Empty", DocumentFileType.TXT, [])
    assert "empty" in res.executive_summary.lower()
    assert res.key_points == []


def test_summarization_detail_levels_dates_risks_and_entities():
    svc = SummarizationService()
    chunks = [
        {
            "id": f"c{i}",
            "content": (
                f"Clause {i} with Acme Corp effective 2027-04-15. "
                "Breach triggers termination penalty and liability."
            ),
            "page_number": i,
            "section_title": f"Section {i}",
        }
        for i in range(1, 9)
    ]

    exec_res = svc.summarize_document(
        "d", "MSA", DocumentFileType.DOCX, chunks, detail_level="EXECUTIVE"
    )
    det_res = svc.summarize_document(
        "d", "MSA", DocumentFileType.DOCX, chunks, detail_level="DETAILED"
    )
    bul_res = svc.summarize_document(
        "d", "MSA", DocumentFileType.DOCX, chunks, detail_level="BULLETS"
    )

    assert len(det_res.key_points) > len(exec_res.key_points)
    assert bul_res.executive_summary.startswith("Key highlights from 'MSA':\n- ")
    assert exec_res.important_dates[0]["date"] == "2027-04-15"
    assert len(exec_res.risks_and_obligations) == 5
    assert any(
        e["name"] == "Acme Corp" and e["type"] == "Organization"
        for e in exec_res.important_entities
    )
