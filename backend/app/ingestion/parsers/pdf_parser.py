import os
import re
from typing import List
from pypdf import PdfReader
from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class PDFParser(BaseDocumentParser):
    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found at {file_path}")

        reader = PdfReader(file_path)
        page_count = len(reader.pages)
        sections: List[ParsedSection] = []
        current_section_title = "Document Overview"

        for page_idx, page in enumerate(reader.pages):
            page_num = page_idx + 1
            text = page.extract_text() or ""
            lines = [line.strip() for line in text.split("\n") if line.strip()]

            para_idx = 0
            for line in lines:
                # Detect potential section headers (short uppercase/title line or numbered header)
                if len(line) < 80 and (line.isupper() or re.match(r"^(\d+(\.\d+)*|[A-Z][0-9]*\.)\s+[A-Z]", line)):
                    current_section_title = line
                    continue

                para_idx += 1
                sections.append(
                    ParsedSection(
                        page_number=page_num,
                        section_title=current_section_title,
                        paragraph_index=para_idx,
                        content=line,
                        metadata={"page_total": page_count, "format": "PDF"}
                    )
                )

        # Fallback if no text extracted
        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Scanned or Empty PDF Document - No selectable text extracted]",
                    metadata={"page_total": page_count}
                )
            )

        title = os.path.basename(file_path)
        return ParsedDocument(
            title=title,
            page_count=page_count,
            sections=sections,
            metadata={"pdf_reader": "pypdf", "page_count": page_count}
        )
