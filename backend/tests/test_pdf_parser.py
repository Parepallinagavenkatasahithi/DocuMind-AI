from unittest.mock import MagicMock, patch

import pytest

from app.ingestion.parsers.pdf_parser import PDFParser


def test_pdf_parser_missing_file():
    parser = PDFParser()
    with pytest.raises(FileNotFoundError):
        parser.parse("/nonexistent/path/missing.pdf")


def test_pdf_parser_groups_wrapped_lines_and_extracts_metadata(tmp_path):
    fake_pdf = tmp_path / "sample.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4 mock")

    fake_page = MagicMock()
    fake_page.extract_text.return_value = (
        "1. INTRODUCTION\nFirst wrapped line\nsecond wrapped line\n\nThird paragraph line."
    )
    fake_reader = MagicMock()
    fake_reader.is_encrypted = False
    fake_reader.pages = [fake_page]
    fake_reader.metadata.title = "Annual Report 2026"
    fake_reader.metadata.author = "Finance Team"

    with patch("app.ingestion.parsers.pdf_parser.PdfReader", return_value=fake_reader):
        parsed = PDFParser().parse(str(fake_pdf))

    assert parsed.title == "Annual Report 2026"
    assert parsed.metadata["author"] == "Finance Team"
    assert len(parsed.sections) == 2
    assert parsed.sections[0].section_title == "1. INTRODUCTION"
    assert parsed.sections[0].content == "First wrapped line second wrapped line"


def test_pdf_parser_handles_encrypted_pdf(tmp_path):
    fake_pdf = tmp_path / "locked.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4 mock")

    fake_reader = MagicMock()
    fake_reader.is_encrypted = True
    fake_reader.decrypt.return_value = 0

    with patch("app.ingestion.parsers.pdf_parser.PdfReader", return_value=fake_reader):
        with pytest.raises(ValueError, match="encrypted"):
            PDFParser().parse(str(fake_pdf))
