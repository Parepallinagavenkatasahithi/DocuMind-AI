from app.services.classification_service import ClassificationService
from app.models.document import DocumentCategory


def test_classification_service():
    svc = ClassificationService()
    chunks = [{"content": "Employee handbook detailing vacation leave, payroll salary, and conduct."}]

    res = svc.classify_document("doc_1", "Employee Policy", chunks)
    assert res.category == DocumentCategory.HR
    assert res.confidence > 0.5
