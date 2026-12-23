import docx

from app.ingestion.parsers.docx_parser import DOCXParser


def test_docx_parser_preserves_inline_table_order(tmp_path):
    path = tmp_path / "ordered.docx"
    d = docx.Document()
    d.add_heading("Pricing", level=1)
    d.add_paragraph("Intro line before table.")
    table = d.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Tier"
    table.cell(0, 1).text = "Price"
    table.cell(1, 0).text = "Pro"
    table.cell(1, 1).text = "$49"
    d.add_heading("Terms", level=1)
    d.add_paragraph("Closing paragraph after table.")
    d.save(str(path))

    parsed = DOCXParser().parse(str(path))
    assert len(parsed.sections) == 3
    assert parsed.sections[0].section_title == "Pricing"
    assert parsed.sections[0].content == "Intro line before table."
    assert parsed.sections[1].section_title == "Pricing"
    assert parsed.sections[1].metadata.get("is_table") is True
    assert "Pro | $49" in parsed.sections[1].content
    assert parsed.sections[2].section_title == "Terms"
    assert parsed.sections[2].content == "Closing paragraph after table."
