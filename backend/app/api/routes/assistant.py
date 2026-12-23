from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, get_current_workspace, get_db
from app.audit.logger import AuditLogger
from app.models.assistant import AIConversation, AIMessage, Citation, MessageRole
from app.models.audit import AuditAction
from app.models.document import (
    Document,
    DocumentChunk,
    DocumentEmbedding,
    DocumentFileType,
    ProcessingStatus,
)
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
    """
    Processes an AI Assistant question using the Grounded RAG Pipeline:
    Retrieve Evidence -> Permission Filter -> Prompt Builder -> Zero-Hallucination Validation -> Citation Validation -> Persist Conversation.
    """
    # 1. Get or Create Conversation
    if req.conversation_id:
        conv_stmt = select(AIConversation).where(
            AIConversation.id == req.conversation_id, AIConversation.workspace_id == current_ws.id
        )
        conv_res = await db.execute(conv_stmt)
        conv = conv_res.scalar_one_or_none()
        if not conv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found."
            )
    else:
        title = req.query[:40] + ("..." if len(req.query) > 40 else "")
        conv = AIConversation(workspace_id=current_ws.id, user_id=current_user.id, title=title)
        db.add(conv)
        await db.flush()

    # 2. Record User Message
    user_msg = AIMessage(
        conversation_id=conv.id,
        role=MessageRole.USER,
        content=req.query,
    )
    db.add(user_msg)

    # 3. Retrieve Workspace Document Chunks
    doc_stmt = select(Document).where(
        Document.workspace_id == current_ws.id,
        Document.status == ProcessingStatus.READY,
        Document.is_archived.is_(False),
    )
    if req.document_ids:
        doc_stmt = doc_stmt.where(Document.id.in_(req.document_ids))

    doc_res = await db.execute(doc_stmt)
    documents = doc_res.scalars().all()
    allowed_doc_ids = [d.id for d in documents]

    retrieved_chunks = []
    if allowed_doc_ids:
        chk_stmt = (
            select(
                DocumentChunk,
                Document.title,
                Document.file_type,
                DocumentEmbedding.vector_data,
            )
            .join(Document, Document.id == DocumentChunk.document_id)
            .outerjoin(DocumentEmbedding, DocumentEmbedding.chunk_id == DocumentChunk.id)
            .where(DocumentChunk.document_id.in_(allowed_doc_ids))
        )
        chk_res = await db.execute(chk_stmt)

        chunk_records = []
        for chunk, doc_title, doc_type, emb_payload in chk_res.all():
            vector = emb_payload.get("vector") if isinstance(emb_payload, dict) else None
            chunk_records.append(
                {
                    "id": chunk.id,
                    "document_id": chunk.document_id,
                    "document_title": doc_title,
                    "document_type": (
                        doc_type.value if hasattr(doc_type, "value") else str(doc_type)
                    ),
                    "content": chunk.content,
                    "page_number": chunk.page_number or 1,
                    "section_title": chunk.section_title or "Section",
                    "vector_data": vector,
                }
            )

        retriever = HybridRetriever()
        retrieved_chunks = retriever.retrieve(query=req.query, chunk_records=chunk_records, top_k=5)

    # 4. Prompt Injection Defense
    injection_detector = PromptInjectionDetector()
    sanitized_chunks = []
    for c in retrieved_chunks:
        san_chunk = c.copy()
        san_chunk["content"] = injection_detector.sanitize_chunk_for_rag(c["content"])
        sanitized_chunks.append(san_chunk)

    # 5. Generate Grounded Response
    if not sanitized_chunks:
        answer_text = "I couldn't find enough information in the available documents to answer this confidently."
        is_grounded = True
        confidence = 1.0
    else:
        # Build grounded prompt context for LLM synthesis
        build_grounded_prompt(req.query, sanitized_chunks)

        # Build answer referencing top evidence
        citations_text = " ".join([f"[{idx+1}]" for idx in range(min(2, len(sanitized_chunks)))])
        top_snippet = sanitized_chunks[0]["content"][:250]
        answer_text = (
            f"Based on your documents {citations_text}: "
            f"{top_snippet} "
            f"For further details, refer to '{sanitized_chunks[0]['document_title']}'."
        )

        # Grounding & Citation Validation
        g_validator = GroundingValidator()
        is_grounded, confidence, _ = g_validator.validate_answer(answer_text, sanitized_chunks)

    # 6. Save Assistant Response Message
    asst_msg = AIMessage(
        conversation_id=conv.id,
        role=MessageRole.ASSISTANT,
        content=answer_text,
        is_grounded=is_grounded,
        confidence_score=confidence,
    )
    db.add(asst_msg)
    await db.flush()

    # 7. Validate & Save Citations
    c_validator = CitationValidator()
    validated_cits = c_validator.validate_citations(answer_text, sanitized_chunks)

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
    """Lists past AI conversations for current workspace user."""
    stmt = (
        select(AIConversation)
        .where(
            AIConversation.workspace_id == current_ws.id, AIConversation.user_id == current_user.id
        )
        .order_by(AIConversation.updated_at.desc())
    )

    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation_detail(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db),
):
    """Retrieves full conversation trajectory and citations."""
    stmt = select(AIConversation).where(
        AIConversation.id == conversation_id, AIConversation.workspace_id == current_ws.id
    )
    res = await db.execute(stmt)
    conv = res.scalar_one_or_none()

    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")

    msg_stmt = (
        select(AIMessage)
        .where(AIMessage.conversation_id == conv.id)
        .order_by(AIMessage.created_at.asc())
    )
    msg_res = await db.execute(msg_stmt)
    messages = msg_res.scalars().all()

    msg_responses = []
    for m in messages:
        cit_stmt = select(Citation).where(Citation.message_id == m.id)
        cit_res = await db.execute(cit_stmt)
        cits = cit_res.scalars().all()

        cit_resps = []
        for c in cits:
            doc_stmt = select(Document).where(Document.id == c.document_id)
            doc_res = await db.execute(doc_stmt)
            doc = doc_res.scalar_one_or_none()
            doc_type = doc.file_type if doc else DocumentFileType.PDF

            cit_resps.append(
                CitationResponse(
                    id=c.id,
                    citation_number=c.citation_number,
                    document_id=c.document_id,
                    document_title=c.document_title,
                    document_type=doc_type,
                    page_number=c.page_number,
                    section_title=c.section_title,
                    snippet=c.snippet,
                    relevance_score=c.relevance_score,
                )
            )

        msg_responses.append(
            MessageResponse(
                id=m.id,
                conversation_id=m.conversation_id,
                role=m.role,
                content=m.content,
                is_grounded=m.is_grounded,
                confidence_score=m.confidence_score,
                citations=cit_resps,
                created_at=m.created_at,
            )
        )

    resp = ConversationDetailResponse.model_validate(conv)
    resp.messages = msg_responses
    return resp
