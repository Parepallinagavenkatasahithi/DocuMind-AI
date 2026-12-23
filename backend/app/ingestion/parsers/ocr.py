from typing import Optional, Protocol


class OCRProvider(Protocol):
    """Protocol for pluggable OCR providers used on scanned/image-only PDF pages."""

    def extract_page_text(self, file_path: str, page_number: int) -> Optional[str]: ...


class NoOpOCRProvider:
    """Default OCR provider when no OCR backend is configured."""

    def extract_page_text(self, file_path: str, page_number: int) -> Optional[str]:
        return None


def get_default_ocr_provider() -> OCRProvider:
    """Returns NoOpOCRProvider when pytesseract/pdf2image are unavailable."""
    return NoOpOCRProvider()
