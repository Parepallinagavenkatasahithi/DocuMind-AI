import hashlib
import os
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_current_user,
    get_current_workspace,
    get_db,
    require_workspace_role,
)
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
from app.models.organization import Workspace, WorkspaceRole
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


def _sha256_file(file_path: str) -> str:
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


async def _index_document_file(db: AsyncSession, doc: Document) -> None:
    parsed_doc = DocumentParserFactory.get_parser(doc.file_type).parse(doc.file_path)
    doc.page_count = parsed_doc.page_count
    chunks = StructuralChunker(target_chunk_size=400, overlap=50).chunk_document(parsed_doc)
    doc.chunk_count = len(chunks)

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
        vec = emb_provider.embed_text(c.content)
        db.add(
            DocumentEmbedding(
                chunk_id=chunk_rec.id,
                provider=settings.EMBEDDING_PROVIDER,
                dimensions=len(vec),
                vector_data={"vector": vec},
            )
        )
        chunk_objects.append({"content": c.content})

    cls_res = ClassificationService().classify_document(doc.id, doc.title, chunk_objects)
    doc.category = cls_res.category
    doc.classification_confidence = cls_res.confidence
    doc.status = ProcessingStatus.READY
    doc.status_message = "Document indexed and search-ready."


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    category: Optional[DocumentCategory] = Form(DocumentCategory.OTHER),
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.EDITOR])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Uploads a document file and runs the ingestion pipeline."""
    sanitized_name, file_type = validate_uploaded_file(file)
    _, file_path, file_size = await save_uploaded_file(file, current_ws.id)
    file_hash = _sha256_file(file_path)

    doc = Document(
        workspace_id=current_ws.id,
        owner_id=current_user.id,
        title=title if title else sanitized_name,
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

    db.add(
        DocumentVersion(
            document_id=doc.id,
            version_number=1,
            filename=sanitized_name,
            file_path=file_path,
            file_hash=file_hash,
            file_size_bytes=file_size,
            uploaded_by_id=current_user.id,
            change_summary="Initial document upload",
        )
    )

    try:
        await _index_document_file(db, doc)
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


@router.post(
    "/{document_id}/versions",
    response_model=DocumentVersionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document_version(
    document_id: str,
    file: UploadFile = File(...),
    change_summary: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.EDITOR])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Uploads a new version of an existing document and re-indexes its chunks."""
    doc = (
        await db.execute(
            select(Document).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    sanitized_name, file_type = validate_uploaded_file(file)
    _, file_path, file_size = await save_uploaded_file(file, current_ws.id)
    file_hash = _sha256_file(file_path)

    next_version = doc.current_version_number + 1
    ver = DocumentVersion(
        document_id=doc.id,
        version_number=next_version,
        filename=sanitized_name,
        file_path=file_path,
        file_hash=file_hash,
        file_size_bytes=file_size,
        uploaded_by_id=current_user.id,
        change_summary=change_summary or f"Version {next_version} upload",
    )
    db.add(ver)

    doc.filename = sanitized_name
    doc.file_path = file_path
    doc.file_type = file_type
    doc.file_size_bytes = file_size
    doc.file_hash = file_hash
    doc.current_version_number = next_version

    # Replace old chunks and re-index the new version
    await db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == doc.id))
    await db.flush()
    try:
        await _index_document_file(db, doc)
    except Exception as e:
        doc.status = ProcessingStatus.FAILED
        doc.status_message = f"Processing error: {str(e)}"

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.DOCUMENT_VERSION_CREATE,
        resource_type="document",
        resource_id=doc.id,
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={"version_number": next_version, "filename": sanitized_name},
    )
    await db.commit()
    await db.refresh(ver)
    return ver


@router.get("/{document_id}/versions/{version_number}/download")
async def download_document_version(
    document_id: str,
    version_number: int,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Downloads a specific historical version of a document."""
    doc = (
        await db.execute(
            select(Document.id).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    ver = (
        await db.execute(
            select(DocumentVersion).where(
                DocumentVersion.document_id == document_id,
                DocumentVersion.version_number == version_number,
            )
        )
    ).scalar_one_or_none()
    if not ver or not os.path.exists(ver.file_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Version file not found.")

    return FileResponse(ver.file_path, filename=ver.filename)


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
    return (await db.execute(stmt)).scalars().all()


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document_detail(
    document_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Retrieves comprehensive details, version history, and chunk previews for a document."""
    doc = (
        await db.execute(
            select(Document).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    versions = (
        (
            await db.execute(
                select(DocumentVersion)
                .where(DocumentVersion.document_id == doc.id)
                .order_by(DocumentVersion.version_number.asc())
            )
        )
        .scalars()
        .all()
    )
    chunks = (
        (
            await db.execute(
                select(DocumentChunk)
                .where(DocumentChunk.document_id == doc.id)
                .order_by(DocumentChunk.chunk_index.asc())
                .limit(20)
            )
        )
        .scalars()
        .all()
    )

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
        versions=[DocumentVersionResponse.model_validate(v) for v in versions],
        chunks_preview=[DocumentChunkResponse.model_validate(c) for c in chunks],
    )


@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Downloads original document file."""
    doc = (
        await db.execute(
            select(Document).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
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
    _role=Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.EDITOR])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Renames document title."""
    doc = (
        await db.execute(
            select(Document).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    doc.title = req.title
    await db.commit()
    await db.refresh(doc)
    return doc


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    _role=Depends(
        require_workspace_role([WorkspaceRole.OWNER, WorkspaceRole.ADMIN, WorkspaceRole.EDITOR])
    ),
    db: AsyncSession = Depends(get_db),
):
    """Deletes document and associated chunks, versions, and file from storage."""
    doc = (
        await db.execute(
            select(Document).where(
                Document.id == document_id, Document.workspace_id == current_ws.id
            )
        )
    ).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    if os.path.exists(doc.file_path):
        try:
            os.remove(doc.file_path)
        except OSError:
            pass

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
