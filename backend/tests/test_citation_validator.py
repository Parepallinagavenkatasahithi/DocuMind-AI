from app.rag.citation_validator import CitationValidator


def test_citation_validator_handles_lists_duplicates_zero_and_invalid():
    validator = CitationValidator()
    chunks = [
        {"id": "c1", "document_id": "d1", "document_title": "Doc 1", "content": "One."},
        {"id": "c2", "document_id": "d2", "document_title": "Doc 2", "content": "Two."},
    ]
    report = validator.validate_citations_with_report(
        "Claim [1, 2], repeat [1], bad [0], fabricated [9].", chunks
    )
    assert [c.citation_number for c in report.valid_citations] == [1, 2]
    assert report.invalid_indices == [9]
