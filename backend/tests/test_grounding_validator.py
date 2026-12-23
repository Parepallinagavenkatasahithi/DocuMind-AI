from app.rag.grounding_validator import GroundingValidator


def test_grounding_validator_catches_unsupported_numbers():
    validator = GroundingValidator()
    chunks = [{"content": "Employees receive 24 days of annual leave per calendar year."}]

    ok, score, _ = validator.validate_answer(
        "Employees receive 24 days of annual leave [1].", chunks
    )
    assert ok is True
    assert score > 0.5

    bad, bad_score, warnings = validator.validate_answer(
        "Employees receive 45 days of annual leave [1].", chunks
    )
    assert bad is False
    assert bad_score < score
    assert any("45" in w for w in warnings)
