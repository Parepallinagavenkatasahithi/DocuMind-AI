import pytest
from app.ingestion.parsers.pdf_parser import PDFParser


def test_pdf_parser_nonexistent():
    parser = PDFParser()
    with pytest.raises(FileNotFoundError):
        parser.parse("nonexistent.pdf")
