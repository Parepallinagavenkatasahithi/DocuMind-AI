import pytest

from app.models.assistant import AIConversation, AIMessage, Citation, MessageRole, SearchQuery
from app.models.document import (
    Document,
    DocumentCategory,
    DocumentFileType,
    ProcessingStatus,
)
from app.models.organization import Organization, Workspace, WorkspaceMember, WorkspaceRole
from app.models.user import User
from app.services.analytics_service import AnalyticsService


@pytest.mark.asyncio
async def test_analytics_service_empty_workspace(db_session):
    svc = AnalyticsService()
    res = await svc.get_dashboard_analytics(db_session, "nonexistent_ws_id")
    assert res.total_documents == 0
    assert res.total_questions_asked == 0
    assert res.active_users_count == 0
    assert res.retrieval_latency_ms == 0.0
    assert res.grounding_validation_rate == 0.0
    assert res.citation_coverage_rate == 0.0


@pytest.mark.asyncio
async def test_analytics_service_scopes_metrics_per_workspace(db_session):
    org = Organization(name="Analytics Org", slug="analytics-org")
    db_session.add(org)
    await db_session.flush()

    ws_a = Workspace(organization_id=org.id, name="WS A", slug="ws-a")
    ws_b = Workspace(organization_id=org.id, name="WS B", slug="ws-b")
    user_1 = User(email="a1@analytics.io", hashed_password="x", full_name="A1")
    user_2 = User(email="a2@analytics.io", hashed_password="x", full_name="A2")
    db_session.add_all([ws_a, ws_b, user_1, user_2])
    await db_session.flush()

    db_session.add_all(
        [
            WorkspaceMember(workspace_id=ws_a.id, user_id=user_1.id, role=WorkspaceRole.OWNER),
            WorkspaceMember(workspace_id=ws_a.id, user_id=user_2.id, role=WorkspaceRole.VIEWER),
            WorkspaceMember(workspace_id=ws_b.id, user_id=user_2.id, role=WorkspaceRole.OWNER),
        ]
    )

    doc_a = Document(
        workspace_id=ws_a.id,
        owner_id=user_1.id,
        title="Doc A",
        filename="a.txt",
        file_path="/tmp/a.txt",
        file_type=DocumentFileType.TXT,
        file_size_bytes=512,
        file_hash="hash_a",
        status=ProcessingStatus.READY,
        category=DocumentCategory.LEGAL,
    )
    db_session.add(doc_a)
    await db_session.flush()

    conv_a = AIConversation(workspace_id=ws_a.id, user_id=user_1.id, title="Conv A")
    conv_b = AIConversation(workspace_id=ws_b.id, user_id=user_2.id, title="Conv B")
    db_session.add_all([conv_a, conv_b])
    await db_session.flush()

    msg_a1 = AIMessage(
        conversation_id=conv_a.id,
        role=MessageRole.ASSISTANT,
        content="Grounded [1]",
        is_grounded=True,
    )
    msg_a2 = AIMessage(
        conversation_id=conv_a.id,
        role=MessageRole.ASSISTANT,
        content="Ungrounded",
        is_grounded=False,
    )
    msg_b1 = AIMessage(
        conversation_id=conv_b.id,
        role=MessageRole.ASSISTANT,
        content="Other tenant message",
        is_grounded=True,
    )
    db_session.add_all([msg_a1, msg_a2, msg_b1])
    await db_session.flush()

    db_session.add(
        Citation(
            message_id=msg_a1.id,
            document_id=doc_a.id,
            citation_number=1,
            document_title="Doc A",
            snippet="snippet",
        )
    )
    db_session.add_all(
        [
            SearchQuery(workspace_id=ws_a.id, user_id=user_1.id, query_text="q1", latency_ms=10.0),
            SearchQuery(workspace_id=ws_a.id, user_id=user_2.id, query_text="q2", latency_ms=30.0),
        ]
    )
    await db_session.commit()

    svc = AnalyticsService()
    res_a = await svc.get_dashboard_analytics(db_session, ws_a.id)
    assert res_a.total_documents == 1
    assert res_a.total_questions_asked == 2  # Must exclude ws_b's assistant message
    assert res_a.active_users_count == 2
    assert res_a.total_searches_performed == 2
    assert res_a.retrieval_latency_ms == 20.0
    assert res_a.grounding_validation_rate == 0.5
    assert res_a.citation_coverage_rate == 0.5

    res_b = await svc.get_dashboard_analytics(db_session, ws_b.id)
    assert res_b.total_questions_asked == 1
    assert res_b.active_users_count == 1
    assert res_b.citation_coverage_rate == 0.0
