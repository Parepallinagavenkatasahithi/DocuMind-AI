from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import PlainTextResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_workspace, get_db
from app.audit.logger import AuditLogger
from app.models.assistant import AIConversation, AIMessage, Citation, MessageRole
from app.models.audit import AuditAction
from app.models.document import Document, DocumentChunk, DocumentFileType, ProcessingStatus
from app.models.organization import Workspace
from app.models.user import User
from app.rag.citation_validator import CitationValidator
from app.rag.grounding_validator import GroundingValidator
from app.rag.prompt_builder import build_grounded_prompt
from app.rag.prompt_injection import PromptInjectionDetector
from app.retrieval.hybrid_retriever import HybridRetriever
from app.schemas.assistant import (
    ChatRequest,
    CitationResponse,
    ConversationDetailResponse,
    ConversationResponse,
    MessageResponse,
)

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


@router.post("/chat", response_model=MessageResponse)
async def chat_query(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    if req.conversation_id:
        conv = (
            await db.execute(
                select(AIConversation).where(
                    AIConversation.id == req.conversation_id,
                    AIConversation.workspace_id == current_ws.id,
                    AIConversation.user_id == current_user.id,
                )
            )
        ).scalar_one_or_none()
        if not conv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found."
            )
    else:
        title = req.query[:40] + ("..." if len(req.query) > 40 else "")
        conv = AIConversation(workspace_id=current_ws.id, user_id=current_user.id, title=title)
        db.add(conv)
        await db.flush()
    db.add(AIMessage(conversation_id=conv.id, role=MessageRole.USER, content=req.query))
    doc_stmt = select(Document).where(
        Document.workspace_id == current_ws.id,
        Document.status == ProcessingStatus.READY,
        Document.is_archived.is_(False),
    )
    if req.document_ids:
        doc_stmt = doc_stmt.where(Document.id.in_(req.document_ids))
    allowed_doc_ids = [d.id for d in (await db.execute(doc_stmt)).scalars().all()]
    retrieved_chunks = []
    if allowed_doc_ids:
        chk_stmt = (
            select(DocumentChunk, Document.title, Document.file_type)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(DocumentChunk.document_id.in_(allowed_doc_ids))
        )
        chunk_records = [
            {
                "id": chunk.id,
                "document_id": chunk.document_id,
                "document_title": doc_title,
                "document_type": doc_type.value if hasattr(doc_type, "value") else str(doc_type),
                "content": chunk.content,
                "page_number": chunk.page_number or 1,
                "section_title": chunk.section_title or "Section",
            }
            for chunk, doc_title, doc_type in (await db.execute(chk_stmt)).all()
        ]
        retrieved_chunks = HybridRetriever().retrieve(
            query=req.query, chunk_records=chunk_records, top_k=5
        )
    injection_detector = PromptInjectionDetector()
    sanitized_chunks = [
        {**c, "content": injection_detector.sanitize_chunk_for_rag(c["content"])}
        for c in retrieved_chunks
    ]
    if not sanitized_chunks:
        answer_text = "I couldn't find enough information in the available documents to answer this confidently."
        is_grounded = True
        confidence = 1.0
    else:
        build_grounded_prompt(req.query, sanitized_chunks)
        citations_text = " ".join([f"[{idx + 1}]" for idx in range(min(2, len(sanitized_chunks)))])
        answer_text = (
            f"Based on your documents {citations_text}: {sanitized_chunks[0]['content'][:250]} "
            f"For further details, refer to '{sanitized_chunks[0]['document_title']}'."
        )
        is_grounded, confidence, _ = GroundingValidator().validate_answer(
            answer_text, sanitized_chunks
        )
    asst_msg = AIMessage(
        conversation_id=conv.id,
        role=MessageRole.ASSISTANT,
        content=answer_text,
        is_grounded=is_grounded,
        confidence_score=confidence,
    )
    db.add(asst_msg)
    await db.flush()
    validated_cits = CitationValidator().validate_citations(answer_text, sanitized_chunks)
    citation_responses: List[CitationResponse] = []
    for v_cit in validated_cits:
        cit_rec = Citation(
            message_id=asst_msg.id,
            document_id=v_cit.document_id,
            chunk_id=v_cit.chunk_id,
            citation_number=v_cit.citation_number,
            document_title=v_cit.document_title,
            page_number=v_cit.page_number,
            section_title=v_cit.section_title,
            snippet=v_cit.snippet,
            relevance_score=v_cit.relevance_score,
        )
        db.add(cit_rec)
        await db.flush()
        citation_responses.append(
            CitationResponse(
                id=cit_rec.id,
                citation_number=v_cit.citation_number,
                document_id=v_cit.document_id,
                document_title=v_cit.document_title,
                document_type=v_cit.document_type,
                page_number=v_cit.page_number,
                section_title=v_cit.section_title,
                snippet=v_cit.snippet,
                relevance_score=v_cit.relevance_score,
            )
        )
    await AuditLogger.log_event(
        db=db,
        action=AuditAction.AI_QUERY,
        resource_type="assistant",
        workspace_id=current_ws.id,
        user_id=current_user.id,
        details={"query": req.query, "conversation_id": conv.id},
    )
    await db.commit()
    return MessageResponse(
        id=asst_msg.id,
        conversation_id=conv.id,
        role=asst_msg.role,
        content=asst_msg.content,
        is_grounded=asst_msg.is_grounded,
        confidence_score=asst_msg.confidence_score,
        citations=citation_responses,
        created_at=asst_msg.created_at,
    )


@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(AIConversation)
        .where(
            AIConversation.workspace_id == current_ws.id,
            AIConversation.user_id == current_user.id,
        )
        .order_by(AIConversation.updated_at.desc())
    )
    return (await db.execute(stmt)).scalars().all()


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation_detail(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    conv = (
        await db.execute(
            select(AIConversation).where(
                AIConversation.id == conversation_id,
                AIConversation.workspace_id == current_ws.id,
                AIConversation.user_id == current_user.id,
            )
        )
    ).scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    messages = (
        (
            await db.execute(
                select(AIMessage)
                .where(AIMessage.conversation_id == conv.id)
                .order_by(AIMessage.created_at.asc())
            )
        )
        .scalars()
        .all()
    )
    citations_by_msg: Dict[str, List[Citation]] = {}
    doc_types_map: Dict[str, DocumentFileType] = {}
    if messages:
        all_cits = (
            (
                await db.execute(
                    select(Citation).where(Citation.message_id.in_([m.id for m in messages]))
                )
            )
            .scalars()
            .all()
        )
        for c in all_cits:
            citations_by_msg.setdefault(c.message_id, []).append(c)
        doc_ids = list({c.document_id for c in all_cits})
        if doc_ids:
            for doc_id, doc_type in (
                await db.execute(
                    select(Document.id, Document.file_type).where(Document.id.in_(doc_ids))
                )
            ).all():
                doc_types_map[doc_id] = doc_type
    msg_responses = [
        MessageResponse(
            id=m.id,
            conversation_id=m.conversation_id,
            role=m.role,
            content=m.content,
            is_grounded=m.is_grounded,
            confidence_score=m.confidence_score,
            citations=[
                CitationResponse(
                    id=c.id,
                    citation_number=c.citation_number,
                    document_id=c.document_id,
                    document_title=c.document_title,
                    document_type=doc_types_map.get(c.document_id, DocumentFileType.PDF),
                    page_number=c.page_number,
                    section_title=c.section_title,
                    snippet=c.snippet,
                    relevance_score=c.relevance_score,
                )
                for c in citations_by_msg.get(m.id, [])
            ],
            created_at=m.created_at,
        )
        for m in messages
    ]
    return ConversationDetailResponse(
        id=conv.id,
        workspace_id=conv.workspace_id,
        user_id=conv.user_id,
        title=conv.title,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=len(msg_responses),
        messages=msg_responses,
    )


@router.get("/conversations/{conversation_id}/export")
async def export_conversation(
    conversation_id: str,
    format: str = Query(default="md", pattern="^(md|json)$"),
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Exports an owned conversation and citations as Markdown or JSON."""
    detail = await get_conversation_detail(conversation_id, current_user, current_ws, db)
    if format == "json":
        return detail.model_dump(mode="json")

    lines = [f"# {detail.title}", ""]
    for msg in detail.messages:
        role = msg.role.value if hasattr(msg.role, "value") else str(msg.role)
        lines.append(f"## {role}")
        lines.append(msg.content)
        if msg.citations:
            lines.append("")
            lines.append("Sources:")
            for c in msg.citations:
                lines.append(
                    f"- [{c.citation_number}] {c.document_title} (p. {c.page_number or 1})"
                )
        lines.append("")
    return PlainTextResponse("\n".join(lines), media_type="text/markdown")
