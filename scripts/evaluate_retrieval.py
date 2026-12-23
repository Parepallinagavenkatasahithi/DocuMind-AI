import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.retrieval.hybrid_retriever import HybridRetriever

EVALUATION_DATASET = [
    {"query": "How many days of annual leave do employees get?", "expected_doc": "d1"},
    {"query": "What is the Monthly Uptime Percentage guarantee?", "expected_doc": "d2"},
    {"query": "What was the revenue for Sales in Q1 2026?", "expected_doc": "d3"},
    {"query": "What database engine is used for production storage?", "expected_doc": "d4"},
    {"query": "What is the termination notice period?", "expected_doc": "d5"},
]

EVAL_CHUNKS = [
    {
        "id": "c1",
        "document_id": "d1",
        "document_title": "Employee Handbook",
        "content": "Employees are entitled to 24 days of paid annual leave per calendar year.",
        "page_number": 1,
        "section_title": "Leave Policy",
    },
    {
        "id": "c2",
        "document_id": "d2",
        "document_title": "SLA Contract",
        "content": "Provider guarantees a Monthly Uptime Percentage of 99.9% for cloud infrastructure.",
        "page_number": 1,
        "section_title": "Availability",
    },
    {
        "id": "c3",
        "document_id": "d3",
        "document_title": "Financial Report",
        "content": "Q1 2026 Sales Revenue: $3,400,000. Expenses: $1,200,000.",
        "page_number": 1,
        "section_title": "Financials",
    },
    {
        "id": "c4",
        "document_id": "d4",
        "document_title": "Architecture Spec",
        "content": "Production storage runs on PostgreSQL 16 with async SQLAlchemy.",
        "page_number": 2,
        "section_title": "Database",
    },
    {
        "id": "c5",
        "document_id": "d5",
        "document_title": "Vendor MSA",
        "content": "Either party may terminate with 30 days written termination notice.",
        "page_number": 4,
        "section_title": "Termination",
    },
]


def compute_retrieval_metrics():
    retriever = HybridRetriever()
    hits_at_1 = 0
    hits_at_3 = 0
    rr_sum = 0.0
    for item in EVALUATION_DATASET:
        results = retriever.retrieve(query=item["query"], chunk_records=EVAL_CHUNKS, top_k=3)
        ranked_docs = [r["document_id"] for r in results]
        if ranked_docs and ranked_docs[0] == item["expected_doc"]:
            hits_at_1 += 1
        if item["expected_doc"] in ranked_docs:
            hits_at_3 += 1
            rr_sum += 1.0 / (ranked_docs.index(item["expected_doc"]) + 1)

    total = len(EVALUATION_DATASET)
    return {
        "total": total,
        "recall_at_1": round(hits_at_1 / total, 4),
        "recall_at_3": round(hits_at_3 / total, 4),
        "mrr": round(rr_sum / total, 4),
    }


def evaluate_retrieval():
    metrics = compute_retrieval_metrics()
    print("=== DocuMind AI RAG Retrieval Evaluation Benchmark ===")
    print(
        f"Recall@1: {metrics['recall_at_1']:.2f} | Recall@3: {metrics['recall_at_3']:.2f} | MRR: {metrics['mrr']:.2f}"
    )
    return metrics["recall_at_3"] >= 0.8 and metrics["mrr"] >= 0.7


if __name__ == "__main__":
    sys.exit(0 if evaluate_retrieval() else 1)
