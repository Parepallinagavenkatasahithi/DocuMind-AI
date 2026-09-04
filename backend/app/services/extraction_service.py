import re
from typing import Any, Dict, List
from app.schemas.intelligence import ExtractFieldSchema, ExtractedFieldResult, ExtractResponse
from app.schemas.assistant import CitationResponse
from app.models.document import DocumentFileType


class ExtractionService:
    def extract_fields(
        self,
        document_id: str,
        document_title: str,
        file_type: DocumentFileType,
        target_fields: List[ExtractFieldSchema],
        chunks: List[Dict[str, Any]]
    ) -> ExtractResponse:
        """
        Extracts requested target fields from document chunks using pattern matching and grounded search.
        Each extracted field is paired with a source citation.
        """
        extracted_results: List[ExtractedFieldResult] = []

        combined_text = " ".join([c.get("content", "") for c in chunks])

        for field in target_fields:
            field_name = field.field_name
            field_desc = field.field_description.lower()

            found_val: Any = "Not specified in document"
            best_chunk = chunks[0] if chunks else None
            confidence = 0.5

            # Search chunks for matching field concepts
            for chunk in chunks:
                content = chunk.get("content", "")
                content_lower = content.lower()

                # If field keyword present in chunk
                if any(w in content_lower for w in field_name.lower().split("_")):
                    # Try extracting pattern
                    if "date" in field_desc or "date" in field_name:
                        date_match = re.search(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4})\b", content, re.IGNORECASE)
                        if date_match:
                            found_val = date_match.group(0)
                            best_chunk = chunk
                            confidence = 0.9
                            break
                    elif "amount" in field_desc or "price" in field_desc or "value" in field_name:
                        val_match = re.search(r"\$[\d,]+(\.\d{2})?", content)
                        if val_match:
                            found_val = val_match.group(0)
                            best_chunk = chunk
                            confidence = 0.88
                            break
                    else:
                        found_val = content[:100] + "..."
                        best_chunk = chunk
                        confidence = 0.75
                        break

            citation = None
            if best_chunk:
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
