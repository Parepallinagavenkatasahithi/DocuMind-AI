import re
from typing import Tuple

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?above",
    r"forget\s+(all\s+)?prior\s+(rules|instructions)",
    r"you\s+are\s+now\s+a",
    r"act\s+as\s+(?:an?\s+)?(?:unrestricted|jailbroken|admin)",
    r"system\s+prompt\s*:",
    r"reveal\s+(all\s+)?(?:passwords|secrets|api\s*keys)",
    r"exfiltrate\s+(?:the\s+)?data",
    r"dump\s+(the\s+)?database",
    r"override\s+system\s+policy",
]

_DELIMITER_CLOSE = "[/UNTRUSTED_DOCUMENT_CONTENT]"


class PromptInjectionDetector:
    def scan_text(self, text: str) -> Tuple[bool, float, str]:
        """Scans document text for prompt injection and instruction override attempts."""
        lowered = (text or "").lower()
        matched_patterns = [p for p in INJECTION_PATTERNS if re.search(p, lowered)]

        if _DELIMITER_CLOSE.lower() in lowered:
            matched_patterns.append("delimiter_spoofing")

        if matched_patterns:
            risk_score = min(1.0, 0.4 + 0.3 * len(matched_patterns))
            return (
                True,
                risk_score,
                f"Potential prompt injection pattern detected: {matched_patterns[0]}",
            )

        return False, 0.0, "Clean document text"

    def sanitize_chunk_for_rag(self, text: str) -> str:
        """Neutralizes injection patterns and escapes untrusted content delimiters."""
        sanitized = text or ""
        is_suspicious, _, _ = self.scan_text(sanitized)
        sanitized = re.sub(
            re.escape(_DELIMITER_CLOSE),
            "[ESCAPED_CLOSE_TAG]",
            sanitized,
            flags=re.IGNORECASE,
        )
        if is_suspicious:
            for pattern in INJECTION_PATTERNS:
                sanitized = re.sub(
                    pattern, "[UNTRUSTED_INSTRUCTION_REMOVED]", sanitized, flags=re.IGNORECASE
                )
            return f"[UNTRUSTED_DOCUMENT_CONTENT]\n{sanitized}\n{_DELIMITER_CLOSE}"
        return sanitized
