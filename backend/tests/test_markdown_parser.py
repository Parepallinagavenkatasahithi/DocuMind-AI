from app.ingestion.parsers.markdown_parser import MarkdownParser


def test_markdown_parser_preserves_headings_and_code_fences(tmp_path):
    md_path = tmp_path / "guide.md"
    md_path.write_text(
        "# Setup\nInstall deps first.\n\n```bash\n# not a heading\npip install -r requirements.txt\n```\n\n## Run\nStart server.",
        encoding="utf-8",
    )
    parsed = MarkdownParser().parse(str(md_path))
    assert len(parsed.sections) == 3
    assert parsed.sections[0].section_title == "Setup"
    assert parsed.sections[1].section_title == "Setup"
    assert "# not a heading" in parsed.sections[1].content
    assert parsed.sections[2].section_title == "Run"
    assert parsed.sections[2].content == "Start server."
