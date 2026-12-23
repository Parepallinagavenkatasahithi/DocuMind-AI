import json
import os
from typing import List

from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class JSONParser(BaseDocumentParser):
    """Parses structured JSON documents into searchable sections keyed by path."""

    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"JSON file not found at {file_path}")

        with open(file_path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)

        sections: List[ParsedSection] = []
        para_idx = 0

        if isinstance(data, dict):
            for key, value in data.items():
                para_idx += 1
                rendered = json.dumps(value, indent=2, ensure_ascii=False)
                sections.append(
                    ParsedSection(
                        page_number=max(1, (para_idx - 1) // 10 + 1),
                        section_title=f"Key: {key}",
                        paragraph_index=para_idx,
                        content=f"{key}: {rendered}",
                        metadata={"format": "JSON", "key": str(key)},
                    )
                )
        elif isinstance(data, list):
            for i in range(0, len(data), 10):
                batch = data[i : i + 10]
                para_idx += 1
                sections.append(
                    ParsedSection(
                        page_number=para_idx,
                        section_title=f"Records {i + 1}-{i + len(batch)}",
                        paragraph_index=para_idx,
                        content=json.dumps(batch, indent=2, ensure_ascii=False),
                        metadata={"format": "JSON", "start_index": i, "count": len(batch)},
                    )
                )
        else:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Root Value",
                    paragraph_index=1,
                    content=json.dumps(data, ensure_ascii=False),
                    metadata={"format": "JSON"},
                )
            )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="JSON Overview",
                    paragraph_index=1,
                    content="[Empty JSON Document]",
                    metadata={"format": "JSON"},
                )
            )

        return ParsedDocument(
            title=os.path.basename(file_path),
            page_count=max(s.page_number or 1 for s in sections),
            sections=sections,
            metadata={"format": "JSON", "section_count": len(sections)},
        )
