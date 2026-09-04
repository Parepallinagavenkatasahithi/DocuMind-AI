from typing import Any, Dict, List
from app.models.document import DocumentCategory
from app.schemas.intelligence import ClassifyResponse

CATEGORY_KEYWORDS = {
    DocumentCategory.LEGAL: ["agreement", "contract", "parties", "indemnity", "jurisdiction", "liability", "clause", "governing law"],
    DocumentCategory.HR: ["handbook", "policy", "employee", "leave", "vacation", "benefits", "conduct", "payroll", "salary"],
    DocumentCategory.FINANCE: ["statement", "revenue", "quarterly", "report", "balance sheet", "expense", "budget", "ebitda", "fiscal"],
    DocumentCategory.ENGINEERING: ["architecture", "api", "database", "infrastructure", "software", "deploy", "specification", "code"],
    DocumentCategory.RESEARCH: ["abstract", "methodology", "study", "data", "analysis", "experiment", "findings", "journal"],
    DocumentCategory.SALES: ["proposal", "customer", "lead", "quota", "pipeline", "pricing", "discount", "client"],
    DocumentCategory.OPERATIONS: ["logistics", "workflow", "process", "inventory", "supply", "standard operating procedure", "sop"],
}


class ClassificationService:
    def classify_document(self, document_id: str, title: str, chunks: List[Dict[str, Any]]) -> ClassifyResponse:
        """
        Classifies a document based on title and content keyword occurrences.
        """
        combined_text = (title + " " + " ".join([c.get("content", "") for c in chunks])).lower()

        scores: Dict[DocumentCategory, int] = {cat: 0 for cat in DocumentCategory}

        for cat, keywords in CATEGORY_KEYWORDS.items():
            for kw in keywords:
                if kw in combined_text:
                    scores[cat] += 1

        best_category = DocumentCategory.OTHER
        max_score = 0

        for cat, score in scores.items():
            if score > max_score:
                max_score = score
                best_category = cat

        if max_score == 0:
            confidence = 0.5
            reasoning = "No strong category keywords matched. Defaulted to OTHER."
        else:
            confidence = min(0.95, 0.6 + 0.05 * max_score)
            reasoning = f"Matched {max_score} category keywords for {best_category.value}."

        return ClassifyResponse(
            document_id=document_id,
            category=best_category,
            confidence=round(confidence, 2),
            reasoning=reasoning,
        )
