# Document Ingestion & Parsers Specification

## Supported Formats

- **PDF**: Page text extraction, heading detection, and coordinate mapping via `pypdf`.
- **DOCX**: XML element parsing, section headings, paragraph styling, and tables via `python-docx`.
- **XLSX & CSV**: Tabular sheet detection, column data types, row previews, and summary statistics via `pandas` & `openpyxl`.
- **TXT**: Plaintext section and paragraph boundary parsing.

## Processing States

```
[UPLOADED] ──> [VALIDATING] ──> [PARSING] ──> [CHUNKING] ──> [EMBEDDING] ──> [INDEXING] ──> [READY]
```
