from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_workspace, get_db
from app.models.document import Document, DocumentChunk
from app.models.organization import Workspace
from app.schemas.intelligence import (
    ClassifyRequest,
    ClassifyResponse,
    CompareRequest,
    CompareResponse,
    ExtractRequest,
    ExtractResponse,
    SummarizeRequest,
    SummarizeResponse,
)
from app.services.classification_service import ClassificationService
from app.services.comparison_service import ComparisonService
from app.services.extraction_service import ExtractionService
from app.services.summarization_service import SummarizationService

router = APIRouter(prefix="/intelligence", tags=["Document Intelligence"])


async def _get_document_chunks(db: AsyncSession, doc_id: str, workspace_id: str):
    doc_stmt = select(Document).where(Document.id == doc_id, Document.workspace_id == workspace_id)
    doc_res = await db.execute(doc_stmt)
    doc = doc_res.scalar_one_or_none()

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Document '{doc_id}' not found."
        )

    chk_stmt = (
        select(DocumentChunk)
        .where(DocumentChunk.document_id == doc.id)
        .order_by(DocumentChunk.chunk_index.asc())
    )
    chk_res = await db.execute(chk_stmt)
    chunks = chk_res.scalars().all()

    chunk_dicts = [
        {
            "id": c.id,
            "document_id": c.document_id,
            "document_title": doc.title,
            "content": c.content,
            "page_number": c.page_number or 1,
            "section_title": c.section_title or "Section",
        }
        for c in chunks
    ]

    return doc, chunk_dicts


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_document(
    req: SummarizeRequest,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Generates hierarchical summary, key highlights, dates, and risks for a document."""
    doc, chunk_dicts = await _get_document_chunks(db, req.document_id, current_ws.id)

    svc = SummarizationService()
    return svc.summarize_document(
        document_id=doc.id,
        document_title=doc.title,
        file_type=doc.file_type,
        chunks=chunk_dicts,
        detail_level=req.detail_level,
    )


@router.post("/extract", response_model=ExtractResponse)
async def extract_structured_information(
    req: ExtractRequest,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Extracts schema-defined target fields returning typed JSON with source citations."""
    doc, chunk_dicts = await _get_document_chunks(db, req.document_id, current_ws.id)

    svc = ExtractionService()
    return svc.extract_fields(
        document_id=doc.id,
        document_title=doc.title,
        file_type=doc.file_type,
        target_fields=req.target_fields,
        chunks=chunk_dicts,
    )


@router.post("/compare", response_model=CompareResponse)
async def compare_documents(
    req: CompareRequest,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Compares two documents side-by-side highlighting matching and differing clauses."""
    doc_a, chunks_a = await _get_document_chunks(db, req.document_a_id, current_ws.id)
    doc_b, chunks_b = await _get_document_chunks(db, req.document_b_id, current_ws.id)

    svc = ComparisonService()
    return svc.compare_documents(
        doc_a_id=doc_a.id,
        doc_a_title=doc_a.title,
        doc_a_chunks=chunks_a,
        doc_b_id=doc_b.id,
        doc_b_title=doc_b.title,
        doc_b_chunks=chunks_b,
        doc_a_file_type=doc_a.file_type,
        doc_b_file_type=doc_b.file_type,
    )


@router.post("/classify", response_model=ClassifyResponse)
async def classify_document(
    req: ClassifyRequest,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Classifies document into HR, LEGAL, FINANCE, ENGINEERING, etc."""
    doc, chunk_dicts = await _get_document_chunks(db, req.document_id, current_ws.id)

    svc = ClassificationService()
    res = svc.classify_document(doc.id, doc.title, chunk_dicts)
    doc.category = res.category
    doc.classification_confidence = res.confidence
    await db.commit()

    return res
