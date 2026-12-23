import os
import re
from typing import List, Optional

from pypdf import PdfReader

from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class PDFParser(BaseDocumentParser):
    def __init__(self, ocr_provider: Optional[object] = None):
        self.ocr_provider = ocr_provider

    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found at {file_path}")

        reader = PdfReader(file_path)
        if getattr(reader, "is_encrypted", False):
            try:
                decrypted = reader.decrypt("")
            except Exception:
                decrypted = 0
            if not decrypted:
                raise ValueError(
                    "PDF document is encrypted and cannot be parsed without a password."
                )

        pdf_meta = getattr(reader, "metadata", None)
        doc_title = (
            str(pdf_meta.title).strip()
            if pdf_meta is not None and getattr(pdf_meta, "title", None)
            else os.path.basename(file_path)
        )
        author = (
            str(pdf_meta.author).strip()
            if pdf_meta is not None and getattr(pdf_meta, "author", None)
            else None
        )

        page_count = len(reader.pages)
        sections: List[ParsedSection] = []
        current_section_title = "Document Overview"
        ocr_used = False
        needs_ocr_pages: List[int] = []

        for page_idx, page in enumerate(reader.pages):
            page_num = page_idx + 1
            raw_text = (page.extract_text() or "").strip()

            if not raw_text and self.ocr_provider is not None:
                ocr_text = self.ocr_provider.extract_page_text(file_path, page_num)
                if ocr_text and ocr_text.strip():
                    raw_text = ocr_text.strip()
                    ocr_used = True

            if not raw_text:
                needs_ocr_pages.append(page_num)
                continue

            # Split on blank lines into paragraphs first, falling back to single-line grouping
            raw_lines = [line.strip() for line in raw_text.splitlines()]
            blocks: List[str] = []
            buf: List[str] = []
            for line in raw_lines:
                if not line:
                    if buf:
                        blocks.append(" ".join(buf))
                        buf = []
                    continue
                is_heading = len(line) < 80 and (
                    line.isupper() or re.match(r"^(\d+(\.\d+)*|[A-Z][0-9]*\.)\s+[A-Z]", line)
                )
                if is_heading:
                    if buf:
                        blocks.append(" ".join(buf))
                        buf = []
                    blocks.append(line)
                else:
                    buf.append(line)
            if buf:
                blocks.append(" ".join(buf))

            para_idx = 0
            for block in blocks:
                if len(block) < 80 and (
                    block.isupper() or re.match(r"^(\d+(\.\d+)*|[A-Z][0-9]*\.)\s+[A-Z]", block)
                ):
                    current_section_title = block
                    continue

                para_idx += 1
                sections.append(
                    ParsedSection(
                        page_number=page_num,
                        section_title=current_section_title,
                        paragraph_index=para_idx,
                        content=block,
                        metadata={"page_total": page_count, "format": "PDF"},
                    )
                )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Scanned or Empty PDF Document - No selectable text extracted]",
                    metadata={"page_total": page_count, "needs_ocr": True},
                )
            )

        metadata = {
            "pdf_reader": "pypdf",
            "page_count": page_count,
            "needs_ocr": bool(needs_ocr_pages),
            "needs_ocr_pages": needs_ocr_pages,
            "ocr_used": ocr_used,
        }
        if author:
            metadata["author"] = author

        return ParsedDocument(
            title=doc_title,
            page_count=page_count,
            sections=sections,
            metadata=metadata,
        )
