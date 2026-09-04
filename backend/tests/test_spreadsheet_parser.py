import os
import pytest
from app.ingestion.parsers.spreadsheet_parser import SpreadsheetParser


def test_csv_parser(tmp_path):
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("Header1,Header2\nValue1,Value2\n")

    parser = SpreadsheetParser()
    parsed = parser.parse(str(csv_file))

    assert parsed.page_count == 1
    assert len(parsed.sections) >= 1
    assert "Header1" in parsed.sections[0].content
