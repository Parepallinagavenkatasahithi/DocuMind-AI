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


class CitationValidationReport(BaseModel):
    valid_citations: List[ValidatedCitation]
    invalid_indices: List[int]


class CitationValidator:
    def extract_citation_numbers(self, text: str) -> List[int]:
        """Extracts inline citation numbers from [1], [1][2], and [1, 2] patterns."""
        found = set()
        for group in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", text or ""):
            for part in group.split(","):
                num = int(part.strip())
                if num > 0:
                    found.add(num)
        return sorted(found)

    def validate_citations_with_report(
        self,
        text: str,
        retrieved_chunks: List[Dict[str, Any]],
    ) -> CitationValidationReport:
        """Returns both valid citations and any out-of-range fabricated indices."""
        citation_indices = self.extract_citation_numbers(text)
        validated: List[ValidatedCitation] = []
        invalid: List[int] = []

        for c_num in citation_indices:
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
            else:
                invalid.append(c_num)

        return CitationValidationReport(valid_citations=validated, invalid_indices=invalid)

    def validate_citations(
        self,
        text: str,
        retrieved_chunks: List[Dict[str, Any]],
    ) -> List[ValidatedCitation]:
        """Validates inline citation indices against retrieved chunk records."""
        return self.validate_citations_with_report(text, retrieved_chunks).valid_citations
