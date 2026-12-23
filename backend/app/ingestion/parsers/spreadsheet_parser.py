import os
from typing import List

import pandas as pd

from app.ingestion.parsers.base_parser import BaseDocumentParser, ParsedDocument, ParsedSection


class SpreadsheetParser(BaseDocumentParser):
    def __init__(self, max_rows_per_sheet: int = 1000, chunk_size: int = 20):
        self.max_rows_per_sheet = max_rows_per_sheet
        self.chunk_size = chunk_size

    def _read_csv(self, file_path: str) -> pd.DataFrame:
        for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
            try:
                return pd.read_csv(file_path, encoding=encoding, sep=None, engine="python")
            except UnicodeDecodeError:
                continue
        return pd.read_csv(file_path, encoding="utf-8", errors="replace")

    def parse(self, file_path: str) -> ParsedDocument:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Spreadsheet file not found at {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        sections: List[ParsedSection] = []

        if ext == ".csv":
            sheets = {"Sheet1": self._read_csv(file_path)}
        else:
            sheets = pd.read_excel(file_path, sheet_name=None)

        sheet_index = 0
        for sheet_name, df in sheets.items():
            sheet_index += 1
            if df.empty:
                continue

            columns_str = ", ".join([f"{c} ({dt})" for c, dt in zip(df.columns, df.dtypes)])
            row_count, col_count = df.shape
            indexed_rows = min(row_count, self.max_rows_per_sheet)
            truncated = row_count > self.max_rows_per_sheet

            stats_lines = []
            for col in df.select_dtypes(include="number").columns[:10]:
                series = df[col].dropna()
                if not series.empty:
                    stats_lines.append(
                        f"- {col}: min={series.min():.2f}, max={series.max():.2f}, "
                        f"mean={series.mean():.2f}, nulls={int(df[col].isna().sum())}"
                    )

            stats_block = ("\nNumeric Stats:\n" + "\n".join(stats_lines)) if stats_lines else ""
            summary_content = (
                f"[Spreadsheet Sheet: '{sheet_name}']\n"
                f"Dimensions: {row_count} rows x {col_count} columns.\n"
                f"Columns: {columns_str}\n"
                f"{stats_block}"
            )

            sections.append(
                ParsedSection(
                    page_number=sheet_index,
                    section_title=f"Sheet: {sheet_name} Overview",
                    paragraph_index=1,
                    content=summary_content,
                    metadata={
                        "sheet_name": sheet_name,
                        "rows": row_count,
                        "cols": col_count,
                        "indexed_rows": indexed_rows,
                        "truncated": truncated,
                    },
                )
            )

            for start_idx in range(0, indexed_rows, self.chunk_size):
                end_idx = min(start_idx + self.chunk_size, indexed_rows)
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
                        },
                    )
                )

        if not sections:
            sections.append(
                ParsedSection(
                    page_number=1,
                    section_title="Spreadsheet Overview",
                    paragraph_index=1,
                    content="[Empty Spreadsheet]",
                    metadata={},
                )
            )

        return ParsedDocument(
            title=os.path.basename(file_path),
            page_count=len(sheets) if sheets else 1,
            sections=sections,
            metadata={"parser": "pandas/openpyxl", "sheet_count": len(sheets)},
        )
