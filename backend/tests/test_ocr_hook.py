from app.ingestion.parsers.ocr import NoOpOCRProvider, get_default_ocr_provider


class FakeOCRProvider:
    def extract_page_text(self, file_path: str, page_number: int):
        return f"OCR extracted text from page {page_number}"


def test_default_ocr_provider_returns_none():
    provider = get_default_ocr_provider()
    assert isinstance(provider, NoOpOCRProvider)
    assert provider.extract_page_text("dummy.pdf", 1) is None


def test_custom_ocr_provider_protocol():
    provider = FakeOCRProvider()
    assert provider.extract_page_text("scan.pdf", 3) == "OCR extracted text from page 3"
