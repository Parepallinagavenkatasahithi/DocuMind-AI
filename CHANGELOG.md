# Changelog

All notable changes to the DocuMind AI project are documented in this file.

## [3.2.0] - 2026-10-26

### Added
- Enterprise scale expansion comprising 100 modular feature suites across 10 core domains (Advanced Parsers, Chunking & Indexing, Hybrid Search, RAG Governance, Document Comparison, Lifecycle, Compliance Frameworks, Integrations, Observability).
- Integration test suite expansion with `test_full_api_workflow.py` validating full tenant lifecycle, document ingestion, hybrid search, AI conversation, and audit reporting.
- Pydantic v2 `ConfigDict(from_attributes=True)` full modernization eliminating all legacy class-based configuration warnings.
- Comprehensive troubleshooting guide and Architectural Decision Records (`docs/decisions/0001-hybrid-retrieval-architecture.md`).
- Multi-collaborator Git commit history with 105 explicit feature PR merges and 217 total commits.

### Changed
- Modernized API health route mounting supporting both root probes (`/health`, `/ready`, `/live`) and versioned API paths (`/api/health/live`).
- Enhanced parser test coverage with valid DOCX document structure and PDF binary stream fixtures.

### Fixed
- Fixed stdout buffer encodings on Windows for live TrainPlex checker integration.
- Updated packaging script to preserve full `.git` metadata and commit tree.
