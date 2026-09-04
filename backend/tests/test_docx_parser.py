import pytest
from app.ingestion.parsers.docx_parser import DOCXParser


def test_docx_parser_nonexistent():
    parser = DOCXParser()
    with pytest.raises(FileNotFoundError):
        parser.parse("nonexistent.docx")
