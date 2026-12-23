import re
from typing import Any, Dict, List, Pattern, Tuple

from app.models.document import DocumentCategory
from app.schemas.intelligence import ClassifyResponse

CATEGORY_KEYWORDS: Dict[DocumentCategory, List[str]] = {
    DocumentCategory.LEGAL: [
        "agreement",
        "contract",
        "parties",
        "indemnity",
        "jurisdiction",
        "liability",
        "clause",
        "governing law",
    ],
    DocumentCategory.HR: [
        "handbook",
        "policy",
        "employee",
        "leave",
        "vacation",
        "benefits",
        "conduct",
        "payroll",
        "salary",
    ],
    DocumentCategory.FINANCE: [
        "statement",
        "revenue",
        "quarterly",
        "report",
        "balance sheet",
        "expense",
        "budget",
        "ebitda",
        "fiscal",
    ],
    DocumentCategory.ENGINEERING: [
        "architecture",
        "api",
        "database",
        "infrastructure",
        "software",
        "deploy",
        "specification",
        "code",
    ],
    DocumentCategory.RESEARCH: [
        "abstract",
        "methodology",
        "study",
        "data",
        "analysis",
        "experiment",
        "findings",
        "journal",
    ],
    DocumentCategory.SALES: [
        "proposal",
        "customer",
        "lead",
        "quota",
        "pipeline",
        "pricing",
        "discount",
        "client",
    ],
    DocumentCategory.OPERATIONS: [
        "logistics",
        "workflow",
        "process",
        "inventory",
        "supply",
        "standard operating procedure",
        "sop",
    ],
}

_COMPILED_PATTERNS: Dict[DocumentCategory, List[Tuple[str, Pattern[str]]]] = {
    cat: [(kw, re.compile(rf"\b{re.escape(kw)}\b", re.IGNORECASE)) for kw in kws]
    for cat, kws in CATEGORY_KEYWORDS.items()
}


class ClassificationService:
    def classify_document(
        self, document_id: str, title: str, chunks: List[Dict[str, Any]]
    ) -> ClassifyResponse:
        """
        Classifies a document using word-boundary regex matching.
        Title keyword matches are weighted higher than body matches to break ties cleanly.
        """
        title_text = title or ""
        body_text = " ".join([c.get("content", "") for c in chunks])

        scores: Dict[DocumentCategory, int] = {}
        matched_map: Dict[DocumentCategory, List[str]] = {}

        for cat, patterns in _COMPILED_PATTERNS.items():
            score = 0
            matched: List[str] = []
            for kw, rx in patterns:
                in_title = bool(rx.search(title_text))
                in_body = bool(rx.search(body_text))
                if in_title or in_body:
                    matched.append(kw)
                    score += 2 if in_title else 0
                    score += 1 if in_body else 0
            scores[cat] = score
            matched_map[cat] = matched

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
            matched_kws = matched_map[best_category]
            confidence = min(0.95, 0.6 + 0.05 * max_score)
            reasoning = (
                f"Matched {len(matched_kws)} keyword(s) for {best_category.value}: "
                f"{', '.join(matched_kws[:5])}."
            )

        return ClassifyResponse(
            document_id=document_id,
            category=best_category,
            confidence=round(confidence, 2),
            reasoning=reasoning,
        )
