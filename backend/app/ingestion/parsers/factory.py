from app.models.document import DocumentFileType
from app.ingestion.parsers.base_parser import BaseDocumentParser
from app.ingestion.parsers.pdf_parser import PDFParser
from app.ingestion.parsers.docx_parser import DOCXParser
from app.ingestion.parsers.spreadsheet_parser import SpreadsheetParser
from app.ingestion.parsers.txt_parser import TXTParser


class DocumentParserFactory:
    @staticmethod
    def get_parser(file_type: DocumentFileType) -> BaseDocumentParser:
        if file_type == DocumentFileType.PDF:
            return PDFParser()
        elif file_type == DocumentFileType.DOCX:
            return DOCXParser()
        elif file_type in (DocumentFileType.XLSX, DocumentFileType.CSV):
            return SpreadsheetParser()
        elif file_type == DocumentFileType.TXT:
            return TXTParser()
        else:
            raise ValueError(f"No parser available for file type: {file_type}")
