from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, get_current_workspace, get_db
from app.audit.logger import AuditLogger
from app.models.audit import AuditAction
from app.models.collection import Collection, CollectionDocument
from app.models.document import Document
from app.models.organization import Workspace
from app.models.user import User
from app.schemas.collection import (
    CollectionCreate,
    CollectionDetailResponse,
    CollectionDocumentAdd,
    CollectionResponse,
    CollectionUpdate,
)
from app.schemas.document import DocumentResponse

router = APIRouter(prefix="/collections", tags=["Collections"])


@router.get("", response_model=List[CollectionResponse])
async def list_collections(
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Lists all collections in the active workspace."""
    stmt = select(Collection).where(Collection.workspace_id == current_ws.id).order_by(Collection.created_at.desc())
    res = await db.execute(stmt)
    collections = res.scalars().all()

    result = []
    for col in collections:
        doc_count_stmt = select(func.count(CollectionDocument.id)).where(CollectionDocument.collection_id == col.id)
        doc_count_res = await db.execute(doc_count_stmt)
        count = doc_count_res.scalar() or 0

        c_resp = CollectionResponse.model_validate(col)
        c_resp.document_count = count
        result.append(c_resp)

    return result


@router.post("", response_model=CollectionResponse, status_code=status.HTTP_201_CREATED)
async def create_collection(
    req: CollectionCreate,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Creates a new document collection."""
    col = Collection(
        workspace_id=current_ws.id,
        name=req.name,
        description=req.description,
        color_accent=req.color_accent or "#6F7650",
        created_by_id=current_user.id,
    )
    db.add(col)

    await AuditLogger.log_event(
        db=db,
        action=AuditAction.COLLECTION_CREATE,
        resource_type="collection",
        resource_id=col.id,
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={"name": col.name}
    )

    await db.commit()
    await db.refresh(col)
    c_resp = CollectionResponse.model_validate(col)
    c_resp.document_count = 0
    return c_resp


@router.get("/{collection_id}", response_model=CollectionDetailResponse)
async def get_collection_detail(
    collection_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Retrieves collection details and associated documents."""
    stmt = select(Collection).where(
        Collection.id == collection_id,
        Collection.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    col = res.scalar_one_or_none()

    if not col:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found.")

    doc_stmt = (
        select(Document)
        .join(CollectionDocument, CollectionDocument.document_id == Document.id)
        .where(CollectionDocument.collection_id == col.id)
    )
    doc_res = await db.execute(doc_stmt)
    documents = doc_res.scalars().all()

    resp = CollectionDetailResponse.model_validate(col)
    resp.document_count = len(documents)
    resp.documents = [DocumentResponse.model_validate(d) for d in documents]
    return resp


@router.post("/{collection_id}/documents", status_code=status.HTTP_200_OK)
async def add_documents_to_collection(
    collection_id: str,
    req: CollectionDocumentAdd,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Adds documents to a collection."""
    stmt = select(Collection).where(
        Collection.id == collection_id,
        Collection.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    col = res.scalar_one_or_none()

    if not col:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found.")

    for doc_id in req.document_ids:
        assoc = CollectionDocument(collection_id=col.id, document_id=doc_id)
        db.add(assoc)

    await db.commit()
    return {"message": f"Successfully added {len(req.document_ids)} document(s) to collection."}


@router.delete("/{collection_id}", status_code=status.HTTP_200_OK)
async def delete_collection(
    collection_id: str,
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Deletes collection record (documents remain intact in workspace)."""
    stmt = select(Collection).where(
        Collection.id == collection_id,
        Collection.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    col = res.scalar_one_or_none()

    if not col:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found.")

    await db.delete(col)
    await db.commit()
    return {"message": "Collection successfully deleted."}
