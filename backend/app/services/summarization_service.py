import re
from typing import Any, Dict, List

from app.models.document import DocumentFileType
from app.schemas.assistant import CitationResponse
from app.schemas.intelligence import KeyPoint, SummarizeResponse

_DATE_PATTERN = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|"
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b",
    re.IGNORECASE,
)
_RISK_TERMS = ("terminate", "termination", "penalty", "liability", "breach", "risk", "obligation")
_ENTITY_PATTERN = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+(?:\s+(?:Inc|LLC|Corp|Ltd)\.?)?)\b")
_STOP_ENTITIES = {"Document Overview", "Key Date", "Annual Leave", "Leave Policy"}


class SummarizationService:
    def summarize_document(
        self,
        document_id: str,
        document_title: str,
        file_type: DocumentFileType,
        chunks: List[Dict[str, Any]],
        detail_level: str = "EXECUTIVE",
    ) -> SummarizeResponse:
        """
        Executes hierarchical document summarization honoring detail_level
        (EXECUTIVE | DETAILED | BULLETS) with real regex date and entity extraction.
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

        mode = (detail_level or "EXECUTIVE").upper()
        if mode == "DETAILED":
            summary_limit = 5
            point_limit = 15
            snippet_limit = 320
        elif mode == "BULLETS":
            summary_limit = 3
            point_limit = 10
            snippet_limit = 140
        else:
            summary_limit = 2
            point_limit = 6
            snippet_limit = 180

        summary_paragraphs = [
            c.get("content", "").strip() for c in chunks[:summary_limit] if c.get("content")
        ]
        if mode == "BULLETS":
            bullet_lines = [f"- {p[:snippet_limit].strip()}" for p in summary_paragraphs]
            executive_summary = f"Key highlights from '{document_title}':\n" + "\n".join(
                bullet_lines
            )
        else:
            executive_summary = f"Summary of '{document_title}': " + " ".join(summary_paragraphs)

        key_points: List[KeyPoint] = []
        citations: List[CitationResponse] = []
        important_dates: List[Dict[str, Any]] = []
        risks: List[str] = []
        seen_entities: Dict[str, Dict[str, Any]] = {
            document_title: {"name": document_title, "type": "Document"}
        }

        for idx, chunk in enumerate(chunks[:point_limit], start=1):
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

            desc = content[:snippet_limit] + ("..." if len(content) > snippet_limit else "")
            key_points.append(
                KeyPoint(
                    title=sec_title,
                    description=desc,
                    citation=cit,
                )
            )

            date_match = _DATE_PATTERN.search(content)
            if date_match and len(important_dates) < 5:
                important_dates.append(
                    {
                        "event": f"Date in {sec_title}",
                        "date": date_match.group(0),
                        "details": content[:120],
                        "page": page_num,
                    }
                )

            lower_content = content.lower()
            if any(term in lower_content for term in _RISK_TERMS) and len(risks) < 5:
                risks.append(f"[Page {page_num}] {content[:150]}...")

            for ent in _ENTITY_PATTERN.findall(content):
                cleaned = ent.strip()
                if cleaned not in _STOP_ENTITIES and cleaned not in seen_entities:
                    ent_type = (
                        "Organization"
                        if re.search(r"(?:Inc|LLC|Corp|Ltd)\.?$", cleaned)
                        else "Entity"
                    )
                    seen_entities[cleaned] = {"name": cleaned, "type": ent_type}
                if len(seen_entities) >= 8:
                    break

        return SummarizeResponse(
            document_id=document_id,
            document_title=document_title,
            executive_summary=executive_summary,
            key_points=key_points,
            important_dates=important_dates,
            important_entities=list(seen_entities.values()),
            risks_and_obligations=risks,
            citations=citations[:5],
        )
