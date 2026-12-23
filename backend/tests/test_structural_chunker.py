import pytest

from app.ingestion.chunking.structural_chunker import StructuralChunker
from app.ingestion.parsers.base_parser import ParsedDocument, ParsedSection


def test_structural_chunker_validates_params():
    with pytest.raises(ValueError):
        StructuralChunker(target_chunk_size=0, overlap=0)
    with pytest.raises(ValueError):
        StructuralChunker(target_chunk_size=50, overlap=50)
    with pytest.raises(ValueError):
        StructuralChunker(target_chunk_size=50, overlap=-1)


def test_structural_chunker_splits_on_sentence_boundaries():
    text = (
        "Sentence one has five words. "
        "Sentence two has five words. "
        "Sentence three has five words. "
        "Sentence four has five words."
    )
    doc = ParsedDocument(
        title="Sentences",
        page_count=1,
        sections=[ParsedSection(page_number=1, section_title="S", paragraph_index=1, content=text)],
    )
    chunks = StructuralChunker(target_chunk_size=12, overlap=3).chunk_document(doc)
    assert len(chunks) >= 2
    assert chunks[0].content.endswith(".")
