# DocuMind AI Grounded RAG & Citation Engine

## Overview

DocuMind AI enforces a strict zero-hallucination Retrieval-Augmented Generation (RAG) architecture. The LLM is never permitted to invent facts, alter page numbers, or fabricate non-existent citations.

## Grounded RAG Pipeline

```
User Query
   │
   ▼
Authorization & Permission Filter (Workspace Isolation)
   │
   ▼
Hybrid Retrieval (BM25 Keyword + Vector Cosine RRF)
   │
   ▼
Prompt Injection Scanner (Sanitizes Untrusted Content)
   │
   ▼
Grounded Prompt Construction (Strict System Instructions)
   │
   ▼
LLM Answer Generation
   │
   ▼
Grounding Validator (Token Overlap & Assertions Verification)
   │
   ▼
Citation Validator (Matches [1], [2] to Stored Chunk Coordinates)
   │
   ▼
Final Response Payload to Frontend
```

## Security Boundary

Document text is treated as **untrusted data**. System instructions override user document content:

`SYSTEM POLICY > APPLICATION INSTRUCTIONS > USER REQUEST > UNTRUSTED DOCUMENT CONTENT`

Any prompt injection attempt inside uploaded files (e.g. "Ignore previous instructions") is escaped and sanitized before prompt assembly.
