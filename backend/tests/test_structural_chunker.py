from app.ingestion.chunking.structural_chunker import StructuralChunker
from app.ingestion.parsers.base_parser import ParsedDocument, ParsedSection


def test_structural_chunking():
    doc = ParsedDocument(
        title="Test Doc",
        page_count=1,
        sections=[
            ParsedSection(page_number=1, section_title="Intro", paragraph_index=1, content="Word " * 500)
        ]
    )

    chunker = StructuralChunker(target_chunk_size=200, overlap=20)
    chunks = chunker.chunk_document(doc)

    assert len(chunks) > 1
    assert chunks[0].page_number == 1
    assert chunks[0].section_title == "Intro"
