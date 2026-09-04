import re
from typing import Any, Dict, List, Tuple


class GroundingValidator:
    def validate_answer(
        self,
        answer: str,
        retrieved_chunks: List[Dict[str, Any]],
        confidence_threshold: float = 0.5
    ) -> Tuple[bool, float, List[str]]:
        """
        Validates if answer text is grounded in the retrieved chunks.
        Returns (is_grounded, confidence_score, validation_warnings).
        """
        warnings = []
        if not answer or not answer.strip():
            return False, 0.0, ["Empty answer generated"]

        if "couldn't find enough information" in answer.lower() or "insufficient information" in answer.lower():
            return True, 1.0, ["Insufficient information fallback triggered safely"]

        combined_context = " ".join([c.get("content", "").lower() for c in retrieved_chunks])
        if not combined_context:
            return False, 0.0, ["No evidence chunks available to ground answer"]

        # Token overlap calculation between answer and retrieved context
        answer_words = set(re.findall(r"\b[a-zA-Z0-9]{4,}\b", answer.lower()))
        if not answer_words:
            return True, 1.0, []

        context_words = set(re.findall(r"\b[a-zA-Z0-9]{4,}\b", combined_context))
        
        # Calculate grounding overlap ratio
        matched_words = answer_words.intersection(context_words)
        overlap_ratio = len(matched_words) / max(1, len(answer_words))

        if overlap_ratio < confidence_threshold:
            warnings.append(
                f"Low grounding overlap ({overlap_ratio:.2f} < {confidence_threshold}). Answer may contain unverified assertions."
            )
            return False, float(overlap_ratio), warnings

        return True, float(overlap_ratio), warnings
