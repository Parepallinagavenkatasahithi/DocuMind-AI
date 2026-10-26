import os
import pytest
from pypdf import PdfWriter
from app.ingestion.parsers.pdf_parser import PDFParser


def test_pdf_parser_nonexistent():
    parser = PDFParser()
    with pytest.raises(FileNotFoundError):
        parser.parse("nonexistent.pdf")


def test_pdf_parser_valid(tmp_path):
    pdf_path = str(tmp_path / "sample.pdf")
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    with open(pdf_path, "wb") as f:
        writer.write(f)

    parser = PDFParser()
    parsed = parser.parse(pdf_path)
    assert parsed.title == "sample.pdf"
    assert parsed.page_count == 1
    assert len(parsed.sections) > 0
