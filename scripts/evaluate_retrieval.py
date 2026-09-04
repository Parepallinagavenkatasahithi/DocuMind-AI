import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.retrieval.hybrid_retriever import HybridRetriever

EVALUATION_DATASET = [
    {
        "query": "How many days of annual leave do employees get?",
        "expected_keywords": ["annual leave", "24 days", "vacation"],
    },
    {
        "query": "What is the uptime guarantee in the SLA agreement?",
        "expected_keywords": ["uptime", "99.9%", "sla"],
    },
    {
        "query": "What was the revenue for Sales in Q1 2026?",
        "expected_keywords": ["revenue", "sales", "q1 2026", "$3400000"],
    },
]


def evaluate_retrieval():
    print("=== DocuMind AI RAG Retrieval Evaluation Benchmark ===")
    retriever = HybridRetriever()

    # Mock chunk collection representing indexed documents
    mock_chunks = [
        {"id": "c1", "document_id": "d1", "document_title": "Employee Handbook", "content": "Employees are entitled to 24 days of paid annual leave per calendar year. You can carry over 5 days.", "page_number": 1, "section_title": "Leave Policy"},
        {"id": "c2", "document_id": "d2", "document_title": "SLA Contract", "content": "Provider guarantees a Monthly Uptime Percentage of 99.9% for all production cloud infrastructure.", "page_number": 1, "section_title": "Availability"},
        {"id": "c3", "document_id": "d3", "document_title": "Financial Report", "content": "Q1 2026 Sales Revenue: $3,400,000. Expenses: $1,200,000.", "page_number": 1, "section_title": "Financials"},
    ]

    total_queries = len(EVALUATION_DATASET)
    passed_queries = 0

    for idx, item in enumerate(EVALUATION_DATASET, start=1):
        query = item["query"]
        results = retriever.retrieve(query=query, chunk_records=mock_chunks, top_k=3)
        
        retrieved_text = " ".join([r["content"].lower() for r in results])
        matched = all(kw.lower() in retrieved_text for kw in item["expected_keywords"])

        if matched:
            passed_queries += 1
            print(f"[{idx}/{total_queries}] PASS: '{query}' -> Top chunk: '{results[0]['document_title']}'")
        else:
            print(f"[{idx}/{total_queries}] FAIL: '{query}'")

    precision = passed_queries / total_queries
    print(f"\nBenchmark Results: Precision@3 = {precision * 100:.1f}% ({passed_queries}/{total_queries} passed)")
    return precision >= 0.8


if __name__ == "__main__":
    success = evaluate_retrieval()
    sys.exit(0 if success else 1)
