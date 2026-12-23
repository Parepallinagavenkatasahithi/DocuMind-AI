from app.ingestion.parsers.txt_parser import TXTParser


def test_txt_parser_handles_bom_crlf_and_markdown_headings(tmp_path):
    p = tmp_path / "bom.txt"
    raw = "\ufeff# Title Heading\r\n\r\n## Sub Heading\r\nParagraph body line.\r\n\r\nSecond paragraph."
    p.write_bytes(raw.encode("utf-8"))

    parsed = TXTParser().parse(str(p))
    assert len(parsed.sections) == 2
    assert parsed.sections[0].section_title == "Sub Heading"
    assert parsed.sections[0].content == "Paragraph body line."
    assert parsed.sections[1].content == "Second paragraph."


def test_txt_parser_falls_back_to_cp1252(tmp_path):
    p = tmp_path / "latin.txt"
    p.write_bytes("Café policy — €50 stipend.".encode("cp1252"))

    parsed = TXTParser().parse(str(p))
    assert "Café" in parsed.sections[0].content
    assert "€50" in parsed.sections[0].content
