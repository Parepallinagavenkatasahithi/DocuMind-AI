from app.ingestion.parsers.spreadsheet_parser import SpreadsheetParser


def test_spreadsheet_parser_indexes_beyond_200_rows_and_computes_stats(tmp_path):
    csv_path = tmp_path / "metrics.csv"
    lines = ["id,revenue"] + [f"{i},{i * 10}" for i in range(1, 251)]
    csv_path.write_text("\n".join(lines), encoding="utf-8")

    parsed = SpreadsheetParser(max_rows_per_sheet=300, chunk_size=50).parse(str(csv_path))
    overview = parsed.sections[0]
    assert overview.metadata["rows"] == 250
    assert overview.metadata["indexed_rows"] == 250
    assert overview.metadata["truncated"] is False
    assert "min=10.00" in overview.content
    assert "max=2500.00" in overview.content
    # 1 overview + 5 batches of 50 rows
    assert len(parsed.sections) == 6
