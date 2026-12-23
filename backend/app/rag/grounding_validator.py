import re
from typing import Any, Dict, List, Tuple

STOP_WORDS = {
    "based",
    "your",
    "documents",
    "further",
    "details",
    "refer",
    "according",
    "to",
    "this",
    "that",
    "with",
    "from",
    "have",
    "more",
}
_NUMBER_RE = re.compile(r"(?:\$|€|£)?\d+(?:,\d{3})*(?:\.\d+)?%?")
_CITATION_RE = re.compile(r"\[\d+(?:\s*,\s*\d+)*\]")


def _normalize_number(token: str) -> str:
    return token.replace(",", "").strip()


class GroundingValidator:
    def validate_answer(
        self,
        answer: str,
        retrieved_chunks: List[Dict[str, Any]],
        confidence_threshold: float = 0.3,
    ) -> Tuple[bool, float, List[str]]:
        """Validates answer text and numeric facts against retrieved chunks."""
        warnings: List[str] = []
        if not answer or not answer.strip():
            return False, 0.0, ["Empty answer generated"]

        lowered = answer.lower()
        if "couldn't find enough information" in lowered or "insufficient information" in lowered:
            return True, 1.0, ["Insufficient information fallback triggered safely"]

        combined_context = " ".join([c.get("content", "").lower() for c in retrieved_chunks])
        if not combined_context:
            return False, 0.0, ["No evidence chunks available to ground answer"]

        # Remove inline citation markers before checking content & numeric facts
        stripped_answer = _CITATION_RE.sub("", lowered)
        all_words = set(re.findall(r"\b[a-zA-Z0-9]{3,}\b", stripped_answer))
        answer_words = {w for w in all_words if w not in STOP_WORDS}
        if not answer_words:
            return True, 1.0, []

        context_words = set(re.findall(r"\b[a-zA-Z0-9]{3,}\b", combined_context))
        overlap_ratio = len(answer_words.intersection(context_words)) / max(1, len(answer_words))

        # Verify numeric facts (counts, percentages, amounts) appear in context
        answer_nums = {_normalize_number(n) for n in _NUMBER_RE.findall(stripped_answer)}
        context_nums = {_normalize_number(n) for n in _NUMBER_RE.findall(combined_context)}
        unsupported_nums = sorted(answer_nums - context_nums)
        if unsupported_nums:
            warnings.append(
                f"Unsupported numeric claim(s) not found in evidence: {', '.join(unsupported_nums)}"
            )
            adjusted = max(0.0, overlap_ratio * 0.5)
            return False, float(adjusted), warnings

        if overlap_ratio < confidence_threshold:
            warnings.append(
                f"Low grounding overlap ({overlap_ratio:.2f} < {confidence_threshold}). "
                "Answer may contain unverified assertions."
            )
            return False, float(overlap_ratio), warnings

        return True, float(overlap_ratio), warnings
