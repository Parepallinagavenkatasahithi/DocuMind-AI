import os
import re
from typing import List
from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class TXTParser(BaseDocumentParser):
    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Text file not found at {file_path}")

        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        sections: List[ParsedSection] = []
        current_section_title = "Document Overview"
        estimated_page = 1
        para_idx = 0

        for p in paragraphs:
            para_idx += 1
            if para_idx % 12 == 0:
                estimated_page += 1

            lines = p.split("\n")
            first_line = lines[0].strip()
            # If first line looks like heading
            if len(first_line) < 80 and (first_line.isupper() or first_line.startswith("#")):
                current_section_title = first_line.lstrip("#").strip()

            sections.append(
                ParsedSection(
                    page_number=estimated_page,
                    section_title=current_section_title,
                    paragraph_index=para_idx,
                    content=p,
                    metadata={"format": "TXT"}
                )
            )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Empty Text File]",
                    metadata={}
                )
            )

        title = os.path.basename(file_path)
        return ParsedDocument(
            title=title,
            page_count=estimated_page,
            sections=sections,
            metadata={"format": "TXT", "estimated_pages": estimated_page}
        )
