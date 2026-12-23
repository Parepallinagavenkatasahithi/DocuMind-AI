import re
from typing import Any, Dict, List

from app.models.document import DocumentFileType
from app.schemas.assistant import CitationResponse
from app.schemas.intelligence import ExtractedFieldResult, ExtractFieldSchema, ExtractResponse

DATE_REGEX = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|"
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b",
    re.IGNORECASE,
)
CURRENCY_REGEX = re.compile(r"(?:\$|€|£|USD\s*)\s*[\d,]+(?:\.\d{2})?", re.IGNORECASE)
PERCENT_REGEX = re.compile(r"\b\d+(?:\.\d+)?%")


class ExtractionService:
    def extract_fields(
        self,
        document_id: str,
        document_title: str,
        file_type: DocumentFileType,
        target_fields: List[ExtractFieldSchema],
        chunks: List[Dict[str, Any]],
    ) -> ExtractResponse:
        """
        Extracts requested target fields from document chunks using grounded pattern matching.
        Returns citation=None and confidence=0.0 when a field is not found in any chunk.
        """
        extracted_results: List[ExtractedFieldResult] = []

        for field in target_fields:
            field_name = field.field_name
            field_name_lower = field_name.lower()
            field_desc = (field.field_description or "").lower()
            keywords = [w for w in re.split(r"[^a-z0-9]+", field_name_lower) if len(w) >= 2]
            if field_name_lower not in keywords and field_name_lower:
                keywords.insert(0, field_name_lower)

            found_val: Any = "Not specified in document"
            best_chunk = None
            confidence = 0.0

            is_date = "date" in field_desc or "date" in field_name_lower
            is_amount = any(
                term in field_desc or term in field_name_lower
                for term in ("amount", "price", "value", "cost", "fee", "salary", "revenue")
            )
            is_percent = any(
                term in field_desc or term in field_name_lower
                for term in ("percent", "rate", "ratio", "sla", "uptime")
            )

            for chunk in chunks:
                content = chunk.get("content", "")
                content_lower = content.lower()

                if not keywords or not any(
                    re.search(rf"\b{re.escape(w)}\b", content_lower) for w in keywords
                ):
                    continue

                if is_date:
                    date_match = DATE_REGEX.search(content)
                    if date_match:
                        found_val = date_match.group(0)
                        best_chunk = chunk
                        confidence = 0.9
                        break
                elif is_amount:
                    val_match = CURRENCY_REGEX.search(content)
                    if val_match:
                        found_val = val_match.group(0).strip()
                        best_chunk = chunk
                        confidence = 0.88
                        break
                elif is_percent:
                    pct_match = PERCENT_REGEX.search(content)
                    if pct_match:
                        found_val = pct_match.group(0)
                        best_chunk = chunk
                        confidence = 0.88
                        break
                else:
                    found_val = content[:160] + ("..." if len(content) > 160 else "")
                    best_chunk = chunk
                    confidence = 0.75
                    break

            citation = None
            if best_chunk is not None:
                citation = CitationResponse(
                    id=best_chunk.get("id", "cit_extract"),
                    citation_number=1,
                    document_id=document_id,
                    document_title=document_title,
                    document_type=file_type,
                    page_number=best_chunk.get("page_number", 1),
                    section_title=best_chunk.get("section_title", "Section"),
                    snippet=best_chunk.get("content", "")[:200],
                    relevance_score=confidence,
                )

            extracted_results.append(
                ExtractedFieldResult(
                    field_name=field_name,
                    value=found_val,
                    confidence=confidence,
                    citation=citation,
                )
            )

        return ExtractResponse(document_id=document_id, extracted_fields=extracted_results)
