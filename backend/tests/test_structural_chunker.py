from app.ingestion.chunking.structural_chunker import StructuralChunker
from app.ingestion.parsers.base_parser import ParsedDocument, ParsedSection


def test_merge_short_sections_same_page_preserves_page_boundary():
    doc = ParsedDocument(
        title="Merge",
        page_count=2,
        sections=[
            ParsedSection(
                page_number=1, section_title="Intro", paragraph_index=1, content="Line one."
            ),
            ParsedSection(
                page_number=1, section_title="Intro", paragraph_index=2, content="Line two."
            ),
            ParsedSection(
                page_number=2, section_title="Intro", paragraph_index=3, content="Page two."
            ),
        ],
    )
    chunks = StructuralChunker(
        target_chunk_size=100, overlap=10, merge_short_sections=True
    ).chunk_document(doc)
    assert len(chunks) == 2
    assert "Line one." in chunks[0].content and "Line two." in chunks[0].content
    assert chunks[1].page_number == 2
