from app.rag.grounding_validator import GroundingValidator


def test_grounding_validator():
    validator = GroundingValidator()
    chunks = [{"content": "Employees get 24 days of annual leave per year."}]

    grounded_ans = "Employees receive 24 days of annual leave per year."
    is_g, score, _ = validator.validate_answer(grounded_ans, chunks)
    assert is_g is True

    ungrounded_ans = "Employees receive unlimited free coffee and gold coins."
    is_g2, score2, _ = validator.validate_answer(ungrounded_ans, chunks, confidence_threshold=0.5)
    assert is_g2 is False
