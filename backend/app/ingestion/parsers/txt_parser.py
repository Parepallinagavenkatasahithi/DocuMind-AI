import os
import re
from typing import List

from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


def _read_text_with_fallback(file_path: str) -> str:
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            with open(file_path, "r", encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


class TXTParser(BaseDocumentParser):
    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Text file not found at {file_path}")

        content = _read_text_with_fallback(file_path).replace("\r\n", "\n").replace("\r", "\n")
        paragraphs = [p.strip() for p in re.split(r"\n{2,}", content) if p.strip()]
        sections: List[ParsedSection] = []
        current_section_title = "Document Overview"
        estimated_page = 1
        para_idx = 0

        for p in paragraphs:
            lines = p.split("\n")
            first_line = lines[0].strip()
            is_md_heading = bool(re.match(r"^#{1,6}\s+\S", first_line))
            is_upper_heading = len(first_line) < 80 and first_line.isupper()

            if is_md_heading or is_upper_heading:
                current_section_title = re.sub(r"^#{1,6}\s+", "", first_line).strip()
                body_lines = lines[1:]
                body_text = "\n".join(body_lines).strip()
                if not body_text:
                    continue
                p = body_text

            para_idx += 1
            if para_idx % 12 == 0:
                estimated_page += 1

            sections.append(
                ParsedSection(
                    page_number=estimated_page,
                    section_title=current_section_title,
                    paragraph_index=para_idx,
                    content=p,
                    metadata={"format": "TXT"},
                )
            )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Empty Text File]",
                    metadata={},
                )
            )

        return ParsedDocument(
            title=os.path.basename(file_path),
            page_count=estimated_page,
            sections=sections,
            metadata={"format": "TXT", "estimated_pages": estimated_page},
        )
