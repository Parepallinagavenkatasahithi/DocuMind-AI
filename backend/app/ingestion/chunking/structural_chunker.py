from typing import Any, Dict, List

from pydantic import BaseModel

from app.ingestion.parsers.base_parser import ParsedDocument, ParsedSection


class ChunkResult(BaseModel):
    chunk_index: int
    content: str
    page_number: int
    section_title: str
    paragraph_index: int
    token_count: int
    metadata: Dict[str, Any]


def merge_small_sections(
    sections: List[ParsedSection], max_words: int = 400
) -> List[ParsedSection]:
    """Merges consecutive short sections sharing the same page_number and section_title."""
    if not sections:
        return []
    merged: List[ParsedSection] = [sections[0].model_copy()]
    for sec in sections[1:]:
        prev = merged[-1]
        same_group = (
            prev.page_number == sec.page_number
            and prev.section_title == sec.section_title
            and not prev.metadata.get("is_table")
            and not sec.metadata.get("is_table")
        )
        combined_words = len(prev.content.split()) + len(sec.content.split())
        if same_group and combined_words <= max_words:
            prev.content = f"{prev.content.rstrip()}\n\n{sec.content.lstrip()}"
        else:
            merged.append(sec.model_copy())
    return merged


class StructuralChunker:
    def __init__(
        self,
        target_chunk_size: int = 400,
        overlap: int = 50,
        merge_short_sections: bool = False,
    ):
        self.target_chunk_size = target_chunk_size
        self.overlap = overlap
        self.merge_short_sections = merge_short_sections

    def estimate_tokens(self, text: str) -> int:
        return max(1, len(text.split()))

    def chunk_document(self, parsed_doc: ParsedDocument) -> List[ChunkResult]:
        sections = (
            merge_small_sections(parsed_doc.sections, max_words=self.target_chunk_size)
            if self.merge_short_sections
            else parsed_doc.sections
        )
        chunks: List[ChunkResult] = []
        chunk_idx = 0

        for section in sections:
            content = section.content.strip()
            if not content:
                continue

            words = content.split()
            page_num = section.page_number or 1
            section_title = section.section_title or "Document Overview"
            para_idx = section.paragraph_index or 1

            if len(words) <= self.target_chunk_size:
                chunk_idx += 1
                chunks.append(
                    ChunkResult(
                        chunk_index=chunk_idx,
                        content=content,
                        page_number=page_num,
                        section_title=section_title,
                        paragraph_index=para_idx,
                        token_count=len(words),
                        metadata=section.metadata,
                    )
                )
            else:
                start = 0
                while start < len(words):
                    end = min(start + self.target_chunk_size, len(words))
                    sub_words = words[start:end]
                    chunk_idx += 1
                    chunks.append(
                        ChunkResult(
                            chunk_index=chunk_idx,
                            content=" ".join(sub_words),
                            page_number=page_num,
                            section_title=section_title,
                            paragraph_index=para_idx,
                            token_count=len(sub_words),
                            metadata=section.metadata,
                        )
                    )
                    if end >= len(words):
                        break
                    start += self.target_chunk_size - self.overlap

        return chunks
