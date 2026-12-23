import importlib.util
import os


def _load_script(name: str):
    path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", name))
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_retrieval_benchmark_meets_threshold():
    mod = _load_script("evaluate_retrieval.py")
    metrics = mod.compute_retrieval_metrics()
    assert metrics["recall_at_3"] >= 0.8
    assert metrics["mrr"] >= 0.7
