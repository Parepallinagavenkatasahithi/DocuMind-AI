import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.rag.grounding_validator import GroundingValidator

GROUNDING_CASES = [
    ("Employees receive 24 days of annual leave [1].", True),
    ("Up to 5 days of unused leave can carry over [1].", True),
    ("I couldn't find enough information in the available documents.", True),
    ("The company provides 100 days sabbatical and free cars.", False),
    ("Completely unrelated astronomy galaxy nebula claim.", False),
]


def evaluate_grounding():
    validator = GroundingValidator()
    chunks = [
        {
            "id": "c1",
            "content": "Employees get 24 days of annual leave. Up to 5 days can carry over.",
        }
    ]
    passed = 0
    for answer, expected in GROUNDING_CASES:
        is_grounded, _score, _warnings = validator.validate_answer(
            answer, chunks, confidence_threshold=0.45
        )
        if is_grounded == expected:
            passed += 1
    print(f"Grounding Benchmark: {passed}/{len(GROUNDING_CASES)} passed")
    return passed == len(GROUNDING_CASES)


if __name__ == "__main__":
    sys.exit(0 if evaluate_grounding() else 1)
