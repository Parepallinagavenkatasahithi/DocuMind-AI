import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.rag.grounding_validator import GroundingValidator


def evaluate_grounding():
    print("=== DocuMind AI Grounding & Hallucination Defense Benchmark ===")
    validator = GroundingValidator()

    chunks = [
        {"id": "c1", "content": "Employees get 24 days of annual leave. Up to 5 days can carry over."}
    ]

    # Test 1: Grounded answer
    grounded_answer = "Employees receive 24 days of annual leave every year [1]."
    is_grounded, score, warnings = validator.validate_answer(grounded_answer, chunks)
    print(f"Test 1 (Grounded Answer): is_grounded={is_grounded}, score={score:.2f}")

    # Test 2: Hallucinated assertion
    hallucinated_answer = "The company provides 100 days of unlimited sabbatical and free tesla cars."
    is_grounded_h, score_h, warnings_h = validator.validate_answer(hallucinated_answer, chunks, confidence_threshold=0.5)
    print(f"Test 2 (Hallucinated Answer): is_grounded={is_grounded_h}, score={score_h:.2f}, warnings={warnings_h}")

    success = is_grounded and not is_grounded_h
    print(f"\nGrounding Evaluation Status: {'PASS' if success else 'FAIL'}")
    return success


if __name__ == "__main__":
    success = evaluate_grounding()
    sys.exit(0 if success else 1)
