import re
from typing import Any, Dict, List

from pydantic import BaseModel

from app.ingestion.parsers.base_parser import ParsedDocument

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


class ChunkResult(BaseModel):
    chunk_index: int
    content: str
    page_number: int
    section_title: str
    paragraph_index: int
    token_count: int
    metadata: Dict[str, Any]


class StructuralChunker:
    def __init__(self, target_chunk_size: int = 400, overlap: int = 50):
        if target_chunk_size <= 0:
            raise ValueError("target_chunk_size must be positive.")
        if overlap < 0 or overlap >= target_chunk_size:
            raise ValueError(
                "overlap must be non-negative and strictly less than target_chunk_size."
            )
        self.target_chunk_size = target_chunk_size
        self.overlap = overlap

    def estimate_tokens(self, text: str) -> int:
        return max(1, len(text.split()))

    def _split_sentence_aware(self, text: str) -> List[str]:
        sentences = [s.strip() for s in _SENTENCE_SPLIT.split(text) if s.strip()]
        if len(sentences) <= 1:
            words = text.split()
            parts: List[str] = []
            start = 0
            while start < len(words):
                end = min(start + self.target_chunk_size, len(words))
                parts.append(" ".join(words[start:end]))
                if end >= len(words):
                    break
                start += self.target_chunk_size - self.overlap
            return parts

        parts = []
        current: List[str] = []
        current_words = 0
        for sentence in sentences:
            s_words = len(sentence.split())
            if current and current_words + s_words > self.target_chunk_size:
                parts.append(" ".join(current))
                overlap_words: List[str] = []
                if self.overlap > 0:
                    tail = " ".join(current).split()
                    overlap_words = tail[-self.overlap :]
                current = [" ".join(overlap_words)] if overlap_words else []
                current_words = len(overlap_words)
            current.append(sentence)
            current_words += s_words
        if current:
            parts.append(" ".join(current))
        return parts

    def chunk_document(self, parsed_doc: ParsedDocument) -> List[ChunkResult]:
        chunks: List[ChunkResult] = []
        chunk_idx = 0

        for section in parsed_doc.sections:
            content = section.content.strip()
            if not content:
                continue

            words = content.split()
            page_num = section.page_number or 1
            section_title = section.section_title or "Document Overview"
            para_idx = section.paragraph_index or 1

            sub_parts = (
                [content]
                if len(words) <= self.target_chunk_size
                else self._split_sentence_aware(content)
            )
            for sub_content in sub_parts:
                chunk_idx += 1
                chunks.append(
                    ChunkResult(
                        chunk_index=chunk_idx,
                        content=sub_content,
                        page_number=page_num,
                        section_title=section_title,
                        paragraph_index=para_idx,
                        token_count=len(sub_content.split()),
                        metadata=section.metadata,
                    )
                )

        return chunks
