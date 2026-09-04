import re
from typing import Any, Dict, List
from pydantic import BaseModel
from app.models.document import DocumentFileType


class ValidatedCitation(BaseModel):
    citation_number: int
    document_id: str
    document_title: str
    document_type: DocumentFileType
    chunk_id: str
    page_number: int
    section_title: str
    snippet: str
    relevance_score: float
    is_valid: bool


class CitationValidator:
    def extract_citation_numbers(self, text: str) -> List[int]:
        """Extracts inline citation numbers like [1], [2] from text."""
        matches = re.findall(r"\[(\d+)\]", text)
        return sorted(list(set([int(m) for m in matches])))

    def validate_citations(
        self,
        text: str,
        retrieved_chunks: List[Dict[str, Any]]
    ) -> List[ValidatedCitation]:
        """
        Validates inline citation indices against retrieved chunk records.
        Filters out invalid or fabricated citations.
        """
        citation_indices = self.extract_citation_numbers(text)
        validated: List[ValidatedCitation] = []

        for c_num in citation_indices:
            # Map index [1] -> chunk 0
            chunk_idx = c_num - 1
            if 0 <= chunk_idx < len(retrieved_chunks):
                chunk = retrieved_chunks[chunk_idx]
                doc_type_str = chunk.get("document_type", "PDF")
                try:
                    doc_type = DocumentFileType(doc_type_str)
                except ValueError:
                    doc_type = DocumentFileType.PDF

                validated.append(
                    ValidatedCitation(
                        citation_number=c_num,
                        document_id=chunk.get("document_id", ""),
                        document_title=chunk.get("document_title", "Document"),
                        document_type=doc_type,
                        chunk_id=chunk.get("id", ""),
                        page_number=chunk.get("page_number", 1),
                        section_title=chunk.get("section_title", "Section"),
                        snippet=chunk.get("content", "")[:300],
                        relevance_score=float(chunk.get("rrf_score", 1.0)),
                        is_valid=True,
                    )
                )

        return validated
