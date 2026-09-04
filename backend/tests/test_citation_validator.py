from app.rag.citation_validator import CitationValidator


def test_citation_validator():
    validator = CitationValidator()
    chunks = [
        {
            "id": "chk_1",
            "document_id": "doc_1",
            "document_title": "Handbook.pdf",
            "document_type": "PDF",
            "page_number": 5,
            "section_title": "Leave",
            "content": "24 days leave",
        }
    ]

    citations = validator.validate_citations("According to policy [1], leave is 24 days.", chunks)
    assert len(citations) == 1
    assert citations[0].document_title == "Handbook.pdf"
    assert citations[0].page_number == 5
