import os
import pytest
import docx
from app.ingestion.parsers.docx_parser import DOCXParser


def test_docx_parser_nonexistent():
    parser = DOCXParser()
    with pytest.raises(FileNotFoundError):
        parser.parse("nonexistent.docx")


def test_docx_parser_valid(tmp_path):
    # Create sample docx
    doc_path = str(tmp_path / "sample.docx")
    doc = docx.Document()
    doc.add_heading("Heading 1: Master Services Agreement", level=1)
    doc.add_paragraph("This is the introductory paragraph of the agreement.")
    
    # Add a table
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Metric"
    table.cell(0, 1).text = "SLA Target"
    table.cell(1, 0).text = "Uptime"
    table.cell(1, 1).text = "99.9%"
    
    doc.save(doc_path)
    
    parser = DOCXParser()
    parsed = parser.parse(doc_path)
    assert parsed.title == "sample.docx"
    assert len(parsed.sections) > 0
    assert any("Master Services Agreement" in s.section_title for s in parsed.sections)
