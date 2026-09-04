from typing import Any, Dict, List
from app.schemas.intelligence import KeyPoint, SummarizeResponse
from app.schemas.assistant import CitationResponse
from app.models.document import DocumentFileType


class SummarizationService:
    def summarize_document(
        self,
        document_id: str,
        document_title: str,
        file_type: DocumentFileType,
        chunks: List[Dict[str, Any]],
        detail_level: str = "EXECUTIVE"
    ) -> SummarizeResponse:
        """
        Executes hierarchical document summarization.
        Aggregates section chunks into executive summary, key points, dates, and risks.
        """
        if not chunks:
            return SummarizeResponse(
                document_id=document_id,
                document_title=document_title,
                executive_summary="Document is empty or has not finished processing.",
                key_points=[],
                important_dates=[],
                important_entities=[],
                risks_and_obligations=[],
                citations=[],
            )

        # Build executive summary from top chunks
        top_chunks = chunks[:5]
        summary_paragraphs = [c.get("content", "") for c in top_chunks]
        executive_summary = f"Summary of '{document_title}': " + " ".join(summary_paragraphs[:2])

        key_points: List[KeyPoint] = []
        citations: List[CitationResponse] = []
        important_dates = []
        risks = []

        for idx, chunk in enumerate(chunks[:10], start=1):
            content = chunk.get("content", "")
            page_num = chunk.get("page_number", 1)
            sec_title = chunk.get("section_title", "Section")

            cit = CitationResponse(
                id=chunk.get("id", f"cit_{idx}"),
                citation_number=idx,
                document_id=document_id,
                document_title=document_title,
                document_type=file_type,
                page_number=page_num,
                section_title=sec_title,
                snippet=content[:200],
                relevance_score=1.0,
            )
            citations.append(cit)

            key_points.append(
                KeyPoint(
                    title=f"{sec_title} Highlight",
                    description=content[:180] + "...",
                    citation=cit,
                )
            )

            # Simple heuristic detection for dates & risks
            if any(term in content.lower() for term in ["expire", "effective", "date", "2026", "2025", "deadline"]):
                important_dates.append({"event": f"Key Date in {sec_title}", "details": content[:120], "page": page_num})

            if any(term in content.lower() for term in ["terminate", "penalty", "liability", "breach", "risk", "obligation"]):
                risks.append(f"[Page {page_num}] {content[:150]}...")

        return SummarizeResponse(
            document_id=document_id,
            document_title=document_title,
            executive_summary=executive_summary,
            key_points=key_points,
            important_dates=important_dates[:5],
            important_entities=[{"name": document_title, "type": "Document"}, {"name": "Workspace Org", "type": "Organization"}],
            risks_and_obligations=risks[:5],
            citations=citations[:5],
        )
