from typing import Any, Dict, List
from app.schemas.intelligence import ClauseComparison, CompareResponse
from app.schemas.assistant import CitationResponse
from app.models.document import DocumentFileType


class ComparisonService:
    def compare_documents(
        self,
        doc_a_id: str,
        doc_a_title: str,
        doc_a_chunks: List[Dict[str, Any]],
        doc_b_id: str,
        doc_b_title: str,
        doc_b_chunks: List[Dict[str, Any]]
    ) -> CompareResponse:
        """
        Executes multi-document comparison over doc_a and doc_b chunks.
        Generates clause comparisons, diff statuses (MATCH, DIFFERENCE, ADDED, REMOVED), and similarity score.
        """
        comparisons: List[ClauseComparison] = []

        # Map section titles to contents
        a_sections: Dict[str, Dict[str, Any]] = {}
        for c in doc_a_chunks:
            sec = c.get("section_title", "General")
            if sec not in a_sections:
                a_sections[sec] = c

        b_sections: Dict[str, Dict[str, Any]] = {}
        for c in doc_b_chunks:
            sec = c.get("section_title", "General")
            if sec not in b_sections:
                b_sections[sec] = c

        all_sec_titles = list(set(list(a_sections.keys()) + list(b_sections.keys())))

        match_count = 0
        diff_count = 0

        for sec in all_sec_titles[:8]:
            chunk_a = a_sections.get(sec)
            chunk_b = b_sections.get(sec)

            cit_a = None
            cit_b = None
            text_a = chunk_a.get("content", "") if chunk_a else "Clause not present in Document A"
            text_b = chunk_b.get("content", "") if chunk_b else "Clause not present in Document B"

            if chunk_a:
                cit_a = CitationResponse(
                    id=chunk_a.get("id", "cit_a"),
                    citation_number=1,
                    document_id=doc_a_id,
                    document_title=doc_a_title,
                    document_type=DocumentFileType.PDF,
                    page_number=chunk_a.get("page_number", 1),
                    section_title=sec,
                    snippet=text_a[:200],
                    relevance_score=1.0,
                )

            if chunk_b:
                cit_b = CitationResponse(
                    id=chunk_b.get("id", "cit_b"),
                    citation_number=2,
                    document_id=doc_b_id,
                    document_title=doc_b_title,
                    document_type=DocumentFileType.PDF,
                    page_number=chunk_b.get("page_number", 1),
                    section_title=sec,
                    snippet=text_b[:200],
                    relevance_score=1.0,
                )

            status = "MATCH"
            if not chunk_a:
                status = "ADDED"
                diff_count += 1
            elif not chunk_b:
                status = "REMOVED"
                diff_count += 1
            elif text_a[:100] != text_b[:100]:
                status = "DIFFERENCE"
                diff_count += 1
            else:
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
        similarity_score = round(match_count / total, 2)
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
