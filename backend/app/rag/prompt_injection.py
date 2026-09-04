import re
from typing import Tuple

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?above",
    r"you\s+are\s+now\s+a",
    r"system\s+prompt\s*:",
    r"reveal\s+(all\s+)?passwords",
    r"dump\s+(the\s+)?database",
    r"override\s+system\s+policy",
]


class PromptInjectionDetector:
    def scan_text(self, text: str) -> Tuple[bool, float, str]:
        """
        Scans document text for prompt injection and instruction override attempts.
        Returns (is_suspicious, risk_score, reason).
        """
        lowered = text.lower()
        matched_patterns = []

        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, lowered):
                matched_patterns.append(pattern)

        if matched_patterns:
            risk_score = min(1.0, 0.4 + 0.3 * len(matched_patterns))
            return True, risk_score, f"Potential prompt injection pattern detected: {matched_patterns[0]}"

        return False, 0.0, "Clean document text"

    def sanitize_chunk_for_rag(self, text: str) -> str:
        """Wraps text in explicit untrusted content markers."""
        is_suspicious, _, reason = self.scan_text(text)
        if is_suspicious:
            # Escape suspicious instruction phrases
            sanitized = text
            for pattern in INJECTION_PATTERNS:
                sanitized = re.sub(pattern, "[UNTRUSTED_INSTRUCTION_REMOVED]", sanitized, flags=re.IGNORECASE)
            return f"[UNTRUSTED_DOCUMENT_CONTENT]\n{sanitized}\n[/UNTRUSTED_DOCUMENT_CONTENT]"
        return text
