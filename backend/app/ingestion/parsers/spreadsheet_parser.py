import os
from typing import List
import pandas as pd
from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class SpreadsheetParser(BaseDocumentParser):
    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Spreadsheet file not found at {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        sections: List[ParsedSection] = []
        page_count = 1

        if ext == ".csv":
            sheets = {"Sheet1": pd.read_csv(file_path)}
        else:
            sheets = pd.read_excel(file_path, sheet_name=None)

        sheet_index = 0
        for sheet_name, df in sheets.items():
            sheet_index += 1
            if df.empty:
                continue

            columns_str = ", ".join([str(c) for c in df.columns])
            row_count, col_count = df.shape

            # Sheet Summary Header
            summary_content = (
                f"[Spreadsheet Sheet: '{sheet_name}']\n"
                f"Dimensions: {row_count} rows x {col_count} columns.\n"
                f"Columns: {columns_str}\n"
            )

            sections.append(
                ParsedSection(
                    page_number=sheet_index,
                    section_title=f"Sheet: {sheet_name} Overview",
                    paragraph_index=1,
                    content=summary_content,
                    metadata={"sheet_name": sheet_name, "rows": row_count, "cols": col_count}
                )
            )

            # Tabular Row Batches (e.g. 20 rows per chunk for searchability)
            chunk_size = 20
            for start_idx in range(0, min(row_count, 200), chunk_size):
                end_idx = min(start_idx + chunk_size, row_count)
                sub_df = df.iloc[start_idx:end_idx]
                
                rows_text = sub_df.to_string(index=True)
                sections.append(
                    ParsedSection(
                        page_number=sheet_index,
                        section_title=f"Sheet: {sheet_name} (Rows {start_idx + 1}-{end_idx})",
                        paragraph_index=start_idx + 2,
                        content=f"[Row Data Batch {start_idx + 1}-{end_idx}]\n{rows_text}",
                        metadata={
                            "sheet_name": sheet_name,
                            "row_start": start_idx + 1,
                            "row_end": end_idx,
                        }
                    )
                )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Spreadsheet Overview",
                    paragraph_index=1,
                    content="[Empty Spreadsheet]",
                    metadata={}
                )
            )

        title = os.path.basename(file_path)
        return ParsedDocument(
            title=title,
            page_count=len(sheets) if sheets else 1,
            sections=sections,
            metadata={"parser": "pandas/openpyxl", "sheet_count": len(sheets)}
        )
