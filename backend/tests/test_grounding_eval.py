import importlib.util
import os


def test_grounding_benchmark_passes():
    path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "evaluate_grounding.py")
    )
    spec = importlib.util.spec_from_file_location("evaluate_grounding", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.evaluate_grounding() is True
