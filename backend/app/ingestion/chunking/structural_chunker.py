from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from app.ingestion.parsers.base_parser import ParsedDocument


class ChunkResult(BaseModel):
    chunk_index: int
    content: str
    page_number: int
    section_title: str
    paragraph_index: int
    token_count: int
    start_char_offset: Optional[int] = None
    end_char_offset: Optional[int] = None
    metadata: Dict[str, Any]


class StructuralChunker:
    def __init__(self, target_chunk_size: int = 400, overlap: int = 50):
        self.target_chunk_size = target_chunk_size
        self.overlap = overlap

    def estimate_tokens(self, text: str) -> int:
        return max(1, len(text.split()))

    def chunk_document(self, parsed_doc: ParsedDocument) -> List[ChunkResult]:
        chunks: List[ChunkResult] = []
        chunk_idx = 0
        cursor = 0

        for section in parsed_doc.sections:
            content = section.content.strip()
            if not content:
                continue

            words = content.split()
            page_num = section.page_number or 1
            section_title = section.section_title or "Document Overview"
            para_idx = section.paragraph_index or 1

            if len(words) <= self.target_chunk_size:
                chunk_idx += 1
                start_offset = cursor
                end_offset = cursor + len(content)
                chunks.append(
                    ChunkResult(
                        chunk_index=chunk_idx,
                        content=content,
                        page_number=page_num,
                        section_title=section_title,
                        paragraph_index=para_idx,
                        token_count=len(words),
                        start_char_offset=start_offset,
                        end_char_offset=end_offset,
                        metadata=section.metadata,
                    )
                )
            else:
                start = 0
                local_offset = 0
                while start < len(words):
                    end = min(start + self.target_chunk_size, len(words))
                    sub_words = words[start:end]
                    sub_content = " ".join(sub_words)

                    chunk_idx += 1
                    start_offset = cursor + local_offset
                    end_offset = start_offset + len(sub_content)
                    chunks.append(
                        ChunkResult(
                            chunk_index=chunk_idx,
                            content=sub_content,
                            page_number=page_num,
                            section_title=section_title,
                            paragraph_index=para_idx,
                            token_count=len(sub_words),
                            start_char_offset=start_offset,
                            end_char_offset=end_offset,
                            metadata=section.metadata,
                        )
                    )

                    if end >= len(words):
                        break
                    step = self.target_chunk_size - self.overlap
                    local_offset += len(" ".join(words[start : start + step])) + 1
                    start += step

            cursor += len(content) + 2

        return chunks
