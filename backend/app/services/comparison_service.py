import re
from typing import Any, Dict, List, Optional

from app.models.document import DocumentFileType
from app.schemas.assistant import CitationResponse
from app.schemas.intelligence import ClauseComparison, CompareResponse


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def _group_chunks_by_section(chunks: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Groups chunks by section_title in encounter order, merging multi-chunk sections."""
    grouped: Dict[str, Dict[str, Any]] = {}
    for chunk in chunks:
        sec = chunk.get("section_title") or "General"
        content = (chunk.get("content") or "").strip()
        if sec not in grouped:
            grouped[sec] = {
                "id": chunk.get("id", ""),
                "page_number": chunk.get("page_number", 1),
                "section_title": sec,
                "content_parts": [content] if content else [],
            }
        elif content:
            grouped[sec]["content_parts"].append(content)
    return grouped


class ComparisonService:
    def compare_documents(
        self,
        doc_a_id: str,
        doc_a_title: str,
        doc_a_chunks: List[Dict[str, Any]],
        doc_b_id: str,
        doc_b_title: str,
        doc_b_chunks: List[Dict[str, Any]],
        doc_a_file_type: DocumentFileType = DocumentFileType.PDF,
        doc_b_file_type: DocumentFileType = DocumentFileType.PDF,
        max_sections: Optional[int] = None,
    ) -> CompareResponse:
        """
        Compares doc_a and doc_b chunks deterministically across merged sections.
        Generates clause comparisons, diff statuses (MATCH, DIFFERENCE, ADDED, REMOVED),
        and an overall similarity score.
        """
        a_sections = _group_chunks_by_section(doc_a_chunks)
        b_sections = _group_chunks_by_section(doc_b_chunks)

        ordered_titles = list(dict.fromkeys([*a_sections.keys(), *b_sections.keys()]))
        if max_sections is not None and max_sections > 0:
            ordered_titles = ordered_titles[:max_sections]

        comparisons: List[ClauseComparison] = []
        match_count = 0
        diff_count = 0

        for sec in ordered_titles:
            sec_a = a_sections.get(sec)
            sec_b = b_sections.get(sec)

            full_a = "\n".join(sec_a["content_parts"]) if sec_a else ""
            full_b = "\n".join(sec_b["content_parts"]) if sec_b else ""

            text_a = full_a if sec_a else "Clause not present in Document A"
            text_b = full_b if sec_b else "Clause not present in Document B"

            cit_a = (
                CitationResponse(
                    id=sec_a["id"] or "cit_a",
                    citation_number=1,
                    document_id=doc_a_id,
                    document_title=doc_a_title,
                    document_type=doc_a_file_type,
                    page_number=sec_a["page_number"],
                    section_title=sec,
                    snippet=text_a[:200],
                    relevance_score=1.0,
                )
                if sec_a
                else None
            )

            cit_b = (
                CitationResponse(
                    id=sec_b["id"] or "cit_b",
                    citation_number=2,
                    document_id=doc_b_id,
                    document_title=doc_b_title,
                    document_type=doc_b_file_type,
                    page_number=sec_b["page_number"],
                    section_title=sec,
                    snippet=text_b[:200],
                    relevance_score=1.0,
                )
                if sec_b
                else None
            )

            if not sec_a:
                status = "ADDED"
                diff_count += 1
            elif not sec_b:
                status = "REMOVED"
                diff_count += 1
            elif _normalize_text(full_a) != _normalize_text(full_b):
                status = "DIFFERENCE"
                diff_count += 1
            else:
                status = "MATCH"
                match_count += 1

            comparisons.append(
                ClauseComparison(
                    topic=sec,
                    doc_a_content=text_a,
                    doc_b_content=text_b,
                    status=status,
                    citation_a=cit_a,
                    citation_b=cit_b,
                )
            )

        total = max(1, len(comparisons))
        similarity_score = round(match_count / total, 2) if comparisons else 0.0
        summary = (
            f"Comparison between '{doc_a_title}' and '{doc_b_title}': "
            f"{match_count} matching sections, {diff_count} differing or unique clauses detected. "
            f"Overall similarity: {int(similarity_score * 100)}%."
        )

        return CompareResponse(
            document_a_id=doc_a_id,
            document_a_title=doc_a_title,
            document_b_id=doc_b_id,
            document_b_title=doc_b_title,
            similarity_score=similarity_score,
            summary_of_differences=summary,
            comparisons=comparisons,
        )
