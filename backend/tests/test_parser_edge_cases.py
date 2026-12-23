import os
import pytest

from app.ingestion.parsers.txt_parser import TXTParser
from app.ingestion.parsers.docx_parser import DOCXParser
from app.ingestion.parsers.pdf_parser import PDFParser
from app.ingestion.parsers.spreadsheet_parser import SpreadsheetParser


def test_parsers_raise_file_not_found():
    missing = "/nonexistent/documind_missing_file"
    for parser, ext in [
        (TXTParser(), ".txt"),
        (DOCXParser(), ".docx"),
        (PDFParser(), ".pdf"),
        (SpreadsheetParser(), ".csv"),
    ]:
        with pytest.raises(FileNotFoundError):
            parser.parse(f"{missing}{ext}")


def test_txt_parser_empty_and_unicode(tmp_path):
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    res = TXTParser().parse(str(empty))
    assert len(res.sections) == 1

    uni = tmp_path / "unicode.txt"
    uni.write_text("Résumé — 日本語 — DocuMind 🚀", encoding="utf-8")
    res_u = TXTParser().parse(str(uni))
    assert "Résumé" in res_u.sections[0].content
    assert os.path.basename(str(uni)) == res_u.title
