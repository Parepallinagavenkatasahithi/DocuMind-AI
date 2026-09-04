from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class ParsedSection(BaseModel):
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    paragraph_index: Optional[int] = None
    content: str
    metadata: Dict[str, Any] = {}


class ParsedDocument(BaseModel):
    title: str
    page_count: int
    sections: List[ParsedSection]
    metadata: Dict[str, Any] = {}


class BaseDocumentParser(ABC):
    @abstractmethod
    def parse(self, file_path: str) -> ParsedDocument:
        """Parses a document file and returns a structured ParsedDocument."""
        pass
