import time

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_workspace, get_db
from app.audit.logger import AuditLogger
from app.models.assistant import SearchQuery
from app.models.audit import AuditAction
from app.models.collection import CollectionDocument
from app.models.document import (
    Document,
    DocumentChunk,
    DocumentEmbedding,
    DocumentFileType,
    ProcessingStatus,
)
from app.models.organization import Workspace
from app.models.user import User
from app.retrieval.hybrid_retriever import HybridRetriever
from app.schemas.search import SearchQueryRequest, SearchResponse, SearchResultItem

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResponse)
async def search_documents(
    req: SearchQueryRequest,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Executes hybrid keyword & vector search across active workspace documents."""
    start_time = time.time()

    doc_stmt = select(Document).where(
        Document.workspace_id == current_ws.id,
        Document.status == ProcessingStatus.READY,
        Document.is_archived.is_(False),
    )

    if req.filters and req.filters.collection_id:
        doc_stmt = doc_stmt.join(
            CollectionDocument, CollectionDocument.document_id == Document.id
        ).where(CollectionDocument.collection_id == req.filters.collection_id)

    doc_res = await db.execute(doc_stmt)
    documents = doc_res.scalars().all()
    allowed_doc_ids = [d.id for d in documents]

    if not allowed_doc_ids:
        return SearchResponse(query=req.query, total_results=0, latency_ms=0.0, results=[])

    # Load chunks along with stored embedding vectors in a single outer join query
    chk_stmt = (
        select(DocumentChunk, Document.title, Document.file_type, DocumentEmbedding.vector_data)
        .join(Document, Document.id == DocumentChunk.document_id)
        .outerjoin(DocumentEmbedding, DocumentEmbedding.chunk_id == DocumentChunk.id)
        .where(DocumentChunk.document_id.in_(allowed_doc_ids))
    )

    rows = (await db.execute(chk_stmt)).all()

    chunk_records = []
    for chunk, doc_title, doc_type, emb_payload in rows:
        metadata = chunk.chunk_metadata or {}
        vector = emb_payload.get("vector") if isinstance(emb_payload, dict) else None
        if vector is None:
            vector = metadata.get("vector")
        chunk_records.append(
            {
                "id": chunk.id,
                "document_id": chunk.document_id,
                "document_title": doc_title,
                "document_type": doc_type.value if hasattr(doc_type, "value") else str(doc_type),
                "content": chunk.content,
                "page_number": chunk.page_number or 1,
                "section_title": chunk.section_title or "Section",
                "vector_data": vector,
                "created_at": chunk.created_at,
            }
        )

    retriever = HybridRetriever()
    retrieved = retriever.retrieve(
        query=req.query,
        chunk_records=chunk_records,
        top_k=req.top_k,
    )

    results = []
    for item in retrieved:
        doc_type_val = item.get("document_type", "PDF")
        try:
            doc_type_enum = DocumentFileType(doc_type_val)
        except ValueError:
            doc_type_enum = DocumentFileType.PDF

        results.append(
            SearchResultItem(
                chunk_id=item["id"],
                document_id=item["document_id"],
                document_title=item["document_title"],
                document_type=doc_type_enum,
                snippet=item["content"][:300],
                page_number=item["page_number"],
                section_title=item["section_title"],
                relevance_score=float(item.get("rrf_score", 1.0)),
                matched_terms=item.get("matched_terms", []),
                created_at=item["created_at"],
            )
        )

    latency_ms = round((time.time() - start_time) * 1000, 2)

    sq = SearchQuery(
        workspace_id=current_ws.id,
        user_id=current_user.id,
        query_text=req.query,
        results_count=len(results),
        latency_ms=latency_ms,
    )
    db.add(sq)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.SEARCH_EXECUTE,
        resource_type="search",
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={"query": req.query, "results_count": len(results)},
    )

    await db.commit()
    return SearchResponse(
        query=req.query,
        total_results=len(results),
        latency_ms=latency_ms,
        results=results,
    )
