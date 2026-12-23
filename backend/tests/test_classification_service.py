from app.models.document import DocumentCategory
from app.services.classification_service import ClassificationService


def test_classification_service():
    svc = ClassificationService()
    chunks = [
        {"content": "Employee handbook detailing vacation leave, payroll salary, and conduct."}
    ]

    res = svc.classify_document("doc_1", "Employee Policy", chunks)
    assert res.category == DocumentCategory.HR
    assert res.confidence > 0.5
    assert "employee" in res.reasoning.lower()


def test_classification_avoids_substring_false_positives():
    svc = ClassificationService()
    # "capital" contains "api" and "sophisticated" contains "sop"
    chunks = [{"content": "A sophisticated capital allocation narrative with no domain terms."}]
    res = svc.classify_document("doc_2", "General Overview", chunks)
    assert res.category == DocumentCategory.OTHER
    assert res.confidence == 0.5


def test_classification_weights_title_matches_for_tie_breaking():
    svc = ClassificationService()
    chunks = [{"content": "This covers both contract clauses and employee leave."}]
    res = svc.classify_document("doc_3", "Master Agreement", chunks)
    assert res.category == DocumentCategory.LEGAL
