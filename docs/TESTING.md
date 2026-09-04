# Testing & Quality Benchmark Suite

## Running Pytest Backend Suite

```bash
cd backend
pytest --cov=app --cov-report=term-missing
```

## Running RAG Evaluation Benchmarks

```bash
python scripts/evaluate_retrieval.py
python scripts/evaluate_grounding.py
python scripts/evaluate_citations.py
```

## Running Trainplex Audit Tool

```bash
python scripts/project_audit.py
```
