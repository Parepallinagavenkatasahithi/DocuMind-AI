from app.ingestion.chunking.structural_chunker import StructuralChunker
from app.ingestion.parsers.base_parser import ParsedDocument, ParsedSection


def test_structural_chunker_tracks_char_offsets():
    doc = ParsedDocument(
        title="Offsets",
        page_count=1,
        sections=[
            ParsedSection(
                page_number=1,
                section_title="Intro",
                paragraph_index=1,
                content="First section text.",
            ),
            ParsedSection(
                page_number=1,
                section_title="Body",
                paragraph_index=2,
                content="Second section text.",
            ),
        ],
    )
    chunks = StructuralChunker(target_chunk_size=100, overlap=10).chunk_document(doc)
    assert len(chunks) == 2
    assert chunks[0].start_char_offset == 0
    assert chunks[0].end_char_offset == len("First section text.")
    assert chunks[1].start_char_offset == len("First section text.") + 2
    assert chunks[1].end_char_offset == chunks[1].start_char_offset + len("Second section text.")
