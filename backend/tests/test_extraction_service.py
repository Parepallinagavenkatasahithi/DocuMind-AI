from app.services.extraction_service import ExtractionService
from app.schemas.intelligence import ExtractFieldSchema
from app.models.document import DocumentFileType


def test_extraction_service():
    svc = ExtractionService()
    fields = [ExtractFieldSchema(field_name="effective_date", field_description="Effective date of agreement")]
    chunks = [
        {"id": "c1", "content": "Agreement effective_date is January 15, 2026.", "page_number": 1, "section_title": "Preamble"}
    ]
    res = svc.extract_fields("doc_1", "SLA Agreement", DocumentFileType.TXT, fields, chunks)

    assert len(res.extracted_fields) == 1
    assert "January 15, 2026" in str(res.extracted_fields[0].value)
