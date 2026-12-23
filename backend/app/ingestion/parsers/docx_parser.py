import os
from typing import List

import docx
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class DOCXParser(BaseDocumentParser):
    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"DOCX file not found at {file_path}")

        doc = docx.Document(file_path)
        sections: List[ParsedSection] = []
        current_section_title = "Document Overview"
        para_idx = 0
        table_idx = 0
        estimated_page = 1

        # Iterate body elements in XML order so tables remain attached to their headings
        for child in doc.element.body.iterchildren():
            if isinstance(child, CT_P):
                elem = Paragraph(child, doc)
                text = elem.text.strip()
                if not text:
                    continue

                style_name = elem.style.name if elem.style else ""
                if style_name.startswith("Heading"):
                    current_section_title = text
                    continue

                para_idx += 1
                if para_idx % 15 == 0:
                    estimated_page += 1

                sections.append(
                    ParsedSection(
                        page_number=estimated_page,
                        section_title=current_section_title,
                        paragraph_index=para_idx,
                        content=text,
                        metadata={"style": style_name},
                    )
                )
            elif isinstance(child, CT_Tbl):
                table = Table(child, doc)
                table_idx += 1
                table_rows = [
                    " | ".join(cell.text.strip() for cell in row.cells) for row in table.rows
                ]
                table_text = "\n".join(table_rows)
                if table_text.strip():
                    para_idx += 1
                    sections.append(
                        ParsedSection(
                            page_number=estimated_page,
                            section_title=current_section_title,
                            paragraph_index=para_idx,
                            content=f"[Table Data]\n{table_text}",
                            metadata={"is_table": True, "table_index": table_idx},
                        )
                    )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Empty DOCX Document]",
                    metadata={},
                )
            )

        return ParsedDocument(
            title=os.path.basename(file_path),
            page_count=estimated_page,
            sections=sections,
            metadata={"docx_parser": "python-docx", "estimated_pages": estimated_page},
        )
