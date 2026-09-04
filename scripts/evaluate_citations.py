import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.rag.citation_validator import CitationValidator


def evaluate_citations():
    print("=== DocuMind AI Citation Integrity Benchmark ===")
    validator = CitationValidator()

    retrieved_chunks = [
        {
            "id": "chunk_001",
            "document_id": "doc_101",
            "document_title": "Employee Handbook.pdf",
            "document_type": "PDF",
            "page_number": 42,
            "section_title": "Leave Policy",
            "content": "Employees are entitled to 24 days of annual leave per year.",
        }
    ]

    text_with_citation = "Employees get 24 days of annual leave [1]."
    validated = validator.validate_citations(text_with_citation, retrieved_chunks)

    print(f"Validated Citations Count: {len(validated)}")
    if validated:
        cit = validated[0]
        print(f"Citation [1]: Doc='{cit.document_title}' | Page={cit.page_number} | Valid={cit.is_valid}")
        success = cit.is_valid and cit.page_number == 42
    else:
        success = False

    print(f"\nCitation Evaluation Status: {'PASS' if success else 'FAIL'}")
    return success


if __name__ == "__main__":
    success = evaluate_citations()
    sys.exit(0 if success else 1)
