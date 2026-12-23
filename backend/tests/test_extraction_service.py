from app.models.document import DocumentFileType
from app.schemas.intelligence import ExtractFieldSchema
from app.services.extraction_service import ExtractionService


def test_extraction_service():
    svc = ExtractionService()
    fields = [
        ExtractFieldSchema(
            field_name="effective_date", field_description="Effective date of agreement"
        )
    ]
    chunks = [
        {
            "id": "c1",
            "content": "Agreement effective_date is January 15, 2026.",
            "page_number": 1,
            "section_title": "Preamble",
        }
    ]
    res = svc.extract_fields("doc_1", "SLA Agreement", DocumentFileType.TXT, fields, chunks)
    assert len(res.extracted_fields) == 1
    assert "January 15, 2026" in str(res.extracted_fields[0].value)
    assert res.extracted_fields[0].citation is not None


def test_extraction_missing_field_returns_no_citation_and_zero_confidence():
    svc = ExtractionService()
    fields = [ExtractFieldSchema(field_name="penalty_fee", field_description="Late penalty amount")]
    chunks = [{"id": "c1", "content": "Annual leave policy covers 24 days.", "page_number": 1}]
    res = svc.extract_fields("doc_1", "Handbook", DocumentFileType.PDF, fields, chunks)
    item = res.extracted_fields[0]
    assert item.value == "Not specified in document"
    assert item.confidence == 0.0
    assert item.citation is None


def test_extraction_iso_date_case_insensitive_currency_and_percent():
    svc = ExtractionService()
    fields = [
        ExtractFieldSchema(field_name="Expiry_Date", field_description="Contract expiration"),
        ExtractFieldSchema(field_name="Contract_Value", field_description="Total price"),
        ExtractFieldSchema(field_name="Uptime_Rate", field_description="Service availability"),
    ]
    chunks = [
        {
            "id": "c1",
            "content": "Expiry date: 2027-03-31. Contract value is $125,000.00 with 99.95% uptime rate.",
            "page_number": 2,
            "section_title": "Commercial Terms",
        }
    ]
    res = svc.extract_fields("doc_2", "MSA", DocumentFileType.PDF, fields, chunks)
    by_name = {f.field_name: f for f in res.extracted_fields}
    assert by_name["Expiry_Date"].value == "2027-03-31"
    assert by_name["Contract_Value"].value == "$125,000.00"
    assert by_name["Uptime_Rate"].value == "99.95%"
