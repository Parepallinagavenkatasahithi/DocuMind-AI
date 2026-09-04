import os
from typing import List
import docx
from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class DOCXParser(BaseDocumentParser):
    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"DOCX file not found at {file_path}")

        doc = docx.Document(file_path)
        sections: List[ParsedSection] = []
        current_section_title = "Document Overview"
        para_idx = 0
        estimated_page = 1

        for elem in doc.paragraphs:
            text = elem.text.strip()
            if not text:
                continue

            # Check if paragraph style is Heading
            if elem.style.name.startswith("Heading"):
                current_section_title = text
                continue

            para_idx += 1
            # Estimate 1 page per 15 paragraphs
            if para_idx % 15 == 0:
                estimated_page += 1

            sections.append(
                ParsedSection(
                    page_number=estimated_page,
                    section_title=current_section_title,
                    paragraph_index=para_idx,
                    content=text,
                    metadata={"style": elem.style.name}
                )
            )

        # Parse tables in DOCX
        for table_idx, table in enumerate(doc.tables):
            table_rows = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_rows.append(" | ".join(row_data))
            
            table_text = "\n".join(table_rows)
            if table_text.strip():
                para_idx += 1
                sections.append(
                    ParsedSection(
                        page_number=estimated_page,
                        section_title=f"Table {table_idx + 1}",
                        paragraph_index=para_idx,
                        content=f"[Table Data]\n{table_text}",
                        metadata={"is_table": True, "table_index": table_idx + 1}
                    )
                )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Document Overview",
                    paragraph_index=1,
                    content="[Empty DOCX Document]",
                    metadata={}
                )
            )

        title = os.path.basename(file_path)
        return ParsedDocument(
            title=title,
            page_count=estimated_page,
            sections=sections,
            metadata={"docx_parser": "python-docx", "estimated_pages": estimated_page}
        )
