import os
import re
from typing import List

from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_FENCE_RE = re.compile(r"^```")


class MarkdownParser(BaseDocumentParser):
    """Code-block-aware Markdown parser preserving heading hierarchy and lists."""

    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Markdown file not found at {file_path}")

        with open(file_path, "r", encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().replace("\r\n", "\n").splitlines()

        sections: List[ParsedSection] = []
        current_title = "Document Overview"
        buffer: List[str] = []
        in_code_block = False
        para_idx = 0

        def _flush():
            nonlocal para_idx
            text = "\n".join(buffer).strip()
            buffer.clear()
            if not text:
                return
            para_idx += 1
            sections.append(
                ParsedSection(
                    page_number=max(1, (para_idx - 1) // 10 + 1),
                    section_title=current_title,
                    paragraph_index=para_idx,
                    content=text,
                    metadata={"format": "MD"},
                )
            )

        for line in lines:
            if _FENCE_RE.match(line.strip()):
                in_code_block = not in_code_block
                buffer.append(line)
                continue

            if not in_code_block:
                heading_match = _HEADING_RE.match(line)
                if heading_match:
                    _flush()
                    current_title = heading_match.group(2).strip()
                    continue
                if not line.strip():
                    _flush()
                    continue

            buffer.append(line)

        _flush()

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Empty Markdown File]",
                    metadata={"format": "MD"},
                )
            )

        page_count = max(s.page_number or 1 for s in sections)
        return ParsedDocument(
            title=os.path.basename(file_path),
            page_count=page_count,
            sections=sections,
            metadata={"format": "MD", "section_count": len(sections)},
        )
