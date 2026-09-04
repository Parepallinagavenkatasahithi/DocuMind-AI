import pytest
from app.ingestion.parsers.txt_parser import TXTParser


def test_txt_parser(tmp_path):
    txt_file = tmp_path / "sample.txt"
    txt_file.write_text("SECTION 1: INTRODUCTION\nThis is paragraph one.\n\nThis is paragraph two.")

    parser = TXTParser()
    parsed = parser.parse(str(txt_file))

    assert len(parsed.sections) == 2
    assert "paragraph one" in parsed.sections[0].content
