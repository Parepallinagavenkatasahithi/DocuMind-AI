import hashlib
import os
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, get_current_workspace, get_db
from app.audit.logger import AuditLogger
from app.core.config import settings
from app.ingestion.chunking.structural_chunker import StructuralChunker
from app.ingestion.parsers.factory import DocumentParserFactory
from app.ingestion.upload import save_uploaded_file, validate_uploaded_file
from app.models.audit import AuditAction
from app.models.document import (
    Document,
    DocumentCategory,
    DocumentChunk,
    DocumentEmbedding,
    DocumentVersion,
    ProcessingStatus,
)
from app.models.organization import Workspace
from app.models.user import User
from app.retrieval.embeddings.provider import get_embedding_provider
from app.schemas.document import (
    DocumentChunkResponse,
    DocumentDetailResponse,
    DocumentRename,
    DocumentResponse,
    DocumentVersionResponse,
)
from app.services.classification_service import ClassificationService

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    category: Optional[DocumentCategory] = Form(DocumentCategory.OTHER),
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """
    Uploads a document file and triggers the ingestion pipeline:
    Validate -> Save -> Parse -> Chunk -> Embed -> Index -> Ready.
    """
    sanitized_name, file_type = validate_uploaded_file(file)
    filename, file_path, file_size = await save_uploaded_file(file, current_ws.id)

    # Compute SHA256 file hash
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    file_hash = sha256_hash.hexdigest()

    doc_title = title if title else sanitized_name

    # 1. Create Document Record
    doc = Document(
        workspace_id=current_ws.id,
        owner_id=current_user.id,
        title=doc_title,
        filename=sanitized_name,
        file_path=file_path,
        file_type=file_type,
        file_size_bytes=file_size,
        file_hash=file_hash,
        status=ProcessingStatus.PARSING,
        category=category,
    )
    db.add(doc)
    await db.flush()

    # 2. Create Initial Version
    ver = DocumentVersion(
        document_id=doc.id,
        version_number=1,
        filename=sanitized_name,
        file_path=file_path,
        file_hash=file_hash,
        file_size_bytes=file_size,
        uploaded_by_id=current_user.id,
        change_summary="Initial document upload",
    )
    db.add(ver)

    try:
        # 3. Parse Document
        parser = DocumentParserFactory.get_parser(file_type)
        parsed_doc = parser.parse(file_path)
        doc.page_count = parsed_doc.page_count
        doc.status = ProcessingStatus.CHUNKING

        # 4. Chunk Document
        chunker = StructuralChunker(target_chunk_size=400, overlap=50)
        chunks = chunker.chunk_document(parsed_doc)
        doc.chunk_count = len(chunks)
        doc.status = ProcessingStatus.EMBEDDING

        # 5. Generate Embeddings & Save Chunks
        emb_provider = get_embedding_provider()
        chunk_objects = []

        for c in chunks:
            chunk_rec = DocumentChunk(
                document_id=doc.id,
                chunk_index=c.chunk_index,
                content=c.content,
                page_number=c.page_number,
                section_title=c.section_title,
                paragraph_index=c.paragraph_index,
                token_count=c.token_count,
                chunk_metadata=c.metadata,
            )
            db.add(chunk_rec)
            await db.flush()

            # Generate embedding
            vec = emb_provider.embed_text(c.content)
            emb_rec = DocumentEmbedding(
                chunk_id=chunk_rec.id,
                provider=settings.EMBEDDING_PROVIDER,
                dimensions=len(vec),
                vector_data={"vector": vec},
            )
            db.add(emb_rec)
            chunk_objects.append({"content": c.content})

        # 6. Auto-classify Category
        classifier = ClassificationService()
        cls_res = classifier.classify_document(doc.id, doc.title, chunk_objects)
        doc.category = cls_res.category
        doc.classification_confidence = cls_res.confidence

        doc.status = ProcessingStatus.READY
        doc.status_message = "Document indexed and search-ready."

    except Exception as e:
        doc.status = ProcessingStatus.FAILED
        doc.status_message = f"Processing error: {str(e)}"

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.DOCUMENT_UPLOAD,
        resource_type="document",
        resource_id=doc.id,
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={"title": doc.title, "filename": sanitized_name, "status": doc.status.value},
    )

    await db.commit()
    await db.refresh(doc)
    return doc


@router.get("", response_model=List[DocumentResponse])
async def list_documents(
    category: Optional[DocumentCategory] = None,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Lists all documents in the active workspace."""
    stmt = select(Document).where(
        Document.workspace_id == current_ws.id, Document.is_archived.is_(False)
    )
    if category:
        stmt = stmt.where(Document.category == category)
    stmt = stmt.order_by(Document.created_at.desc())

    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document_detail(
    document_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Retrieves comprehensive details, version history, and chunk previews for a document."""
    stmt = select(Document).where(
        Document.id == document_id, Document.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    doc = res.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    # Load versions
    ver_stmt = (
        select(DocumentVersion)
        .where(DocumentVersion.document_id == doc.id)
        .order_by(DocumentVersion.version_number.asc())
    )
    ver_res = await db.execute(ver_stmt)
    versions = ver_res.scalars().all()

    # Load chunks preview
    chk_stmt = (
        select(DocumentChunk)
        .where(DocumentChunk.document_id == doc.id)
        .order_by(DocumentChunk.chunk_index.asc())
        .limit(20)
    )
    chk_res = await db.execute(chk_stmt)
    chunks = chk_res.scalars().all()
    ver_resps = [DocumentVersionResponse.model_validate(v) for v in versions]
    chk_resps = [DocumentChunkResponse.model_validate(c) for c in chunks]

    return DocumentDetailResponse(
        id=doc.id,
        workspace_id=doc.workspace_id,
        owner_id=doc.owner_id,
        title=doc.title,
        filename=doc.filename,
        file_type=doc.file_type,
        file_size_bytes=doc.file_size_bytes,
        file_hash=doc.file_hash,
        status=doc.status,
        status_message=doc.status_message,
        category=doc.category,
        classification_confidence=doc.classification_confidence,
        current_version_number=doc.current_version_number,
        page_count=doc.page_count,
        chunk_count=doc.chunk_count,
        is_archived=doc.is_archived,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
        versions=ver_resps,
        chunks_preview=chk_resps,
    )


@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Downloads original document file."""
    stmt = select(Document).where(
        Document.id == document_id, Document.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    doc = res.scalar_one_or_none()

    if not doc or not os.path.exists(doc.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="File not found on storage server."
        )

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.DOCUMENT_DOWNLOAD,
        resource_type="document",
        resource_id=doc.id,
        workspace_id=current_ws.id,
        user_id=current_user.id,
    )

    return FileResponse(doc.file_path, filename=doc.filename)


@router.put("/{document_id}/rename", response_model=DocumentResponse)
async def rename_document(
    document_id: str,
    req: DocumentRename,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Renames document title."""
    stmt = select(Document).where(
        Document.id == document_id, Document.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    doc = res.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    doc.title = req.title
    await db.commit()
    await db.refresh(doc)
    return doc


def _safe_remove_storage_file(path: str) -> bool:
    """Deletes a file only if it resolves inside settings.STORAGE_DIR."""
    if not path:
        return False
    storage_root = os.path.realpath(settings.STORAGE_DIR)
    resolved_target = os.path.realpath(path)
    try:
        if os.path.commonpath([storage_root, resolved_target]) != storage_root:
            return False
    except ValueError:
        return False
    if os.path.isfile(resolved_target):
        try:
            os.remove(resolved_target)
            return True
        except OSError:
            return False
    return False


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Deletes document and associated chunks, versions, and all stored files."""
    stmt = select(Document).where(
        Document.id == document_id,
        Document.workspace_id == current_ws.id,
    )
    res = await db.execute(stmt)
    doc = res.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    # Collect primary file path and all historical version file paths
    ver_stmt = select(DocumentVersion.file_path).where(DocumentVersion.document_id == doc.id)
    version_paths = (await db.execute(ver_stmt)).scalars().all()
    paths_to_remove = {doc.file_path, *version_paths}
    for file_path in paths_to_remove:
        _safe_remove_storage_file(file_path)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.DOCUMENT_DELETE,
        resource_type="document",
        resource_id=doc.id,
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={"title": doc.title},
    )

    await db.delete(doc)
    await db.commit()
    return {"message": "Document successfully deleted."}
