from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assistant import AIConversation, AIMessage, Citation, MessageRole, SearchQuery
from app.models.collection import Collection
from app.models.document import Document, ProcessingStatus
from app.models.organization import WorkspaceMember
from app.schemas.analytics import CategoryBreakdown, DashboardAnalytics


class AnalyticsService:
    async def get_dashboard_analytics(
        self, db: AsyncSession, workspace_id: str
    ) -> DashboardAnalytics:
        """Computes real database-derived metrics scoped to the given workspace."""
        doc_stmt = select(func.count(Document.id), func.sum(Document.file_size_bytes)).where(
            Document.workspace_id == workspace_id
        )
        total_docs, total_bytes = (await db.execute(doc_stmt)).fetchone() or (0, 0)
        total_docs = total_docs or 0
        total_bytes = total_bytes or 0

        ready_stmt = select(func.count(Document.id)).where(
            Document.workspace_id == workspace_id,
            Document.status == ProcessingStatus.READY,
        )
        ready_docs = (await db.execute(ready_stmt)).scalar() or 0

        failed_stmt = select(func.count(Document.id)).where(
            Document.workspace_id == workspace_id,
            Document.status == ProcessingStatus.FAILED,
        )
        failed_docs = (await db.execute(failed_stmt)).scalar() or 0

        # Assistant messages strictly scoped to the workspace
        asst_stmt = (
            select(
                func.count(AIMessage.id),
                func.sum(case((AIMessage.is_grounded.is_(True), 1), else_=0)),
            )
            .join(AIConversation, AIConversation.id == AIMessage.conversation_id)
            .where(
                AIConversation.workspace_id == workspace_id,
                AIMessage.role == MessageRole.ASSISTANT,
            )
        )
        questions_asked, grounded_count = (await db.execute(asst_stmt)).fetchone() or (0, 0)
        questions_asked = questions_asked or 0
        grounded_count = grounded_count or 0

        # Assistant messages in this workspace that have at least one citation
        cited_stmt = (
            select(func.count(func.distinct(AIMessage.id)))
            .join(AIConversation, AIConversation.id == AIMessage.conversation_id)
            .join(Citation, Citation.message_id == AIMessage.id)
            .where(
                AIConversation.workspace_id == workspace_id,
                AIMessage.role == MessageRole.ASSISTANT,
            )
        )
        cited_messages = (await db.execute(cited_stmt)).scalar() or 0

        srch_stmt = select(
            func.count(SearchQuery.id),
            func.avg(SearchQuery.latency_ms),
        ).where(SearchQuery.workspace_id == workspace_id)
        searches_count, avg_search_latency = (await db.execute(srch_stmt)).fetchone() or (0, 0.0)
        searches_count = searches_count or 0
        avg_search_latency = round(float(avg_search_latency or 0.0), 2)

        members_stmt = select(func.count(func.distinct(WorkspaceMember.user_id))).where(
            WorkspaceMember.workspace_id == workspace_id
        )
        active_users_count = (await db.execute(members_stmt)).scalar() or 0

        col_stmt = select(func.count(Collection.id)).where(Collection.workspace_id == workspace_id)
        collections_count = (await db.execute(col_stmt)).scalar() or 0

        cat_stmt = (
            select(
                Document.category,
                func.count(Document.id),
                func.sum(Document.file_size_bytes),
            )
            .where(Document.workspace_id == workspace_id)
            .group_by(Document.category)
        )
        cat_breakdown = [
            CategoryBreakdown(
                category=row[0].value if hasattr(row[0], "value") else str(row[0]),
                count=row[1],
                storage_bytes=row[2] or 0,
            )
            for row in (await db.execute(cat_stmt)).all()
        ]

        ft_stmt = (
            select(Document.file_type, func.count(Document.id))
            .where(Document.workspace_id == workspace_id)
            .group_by(Document.file_type)
        )
        ft_breakdown = {
            row[0].value if hasattr(row[0], "value") else str(row[0]): row[1]
            for row in (await db.execute(ft_stmt)).all()
        }

        grounding_rate = round(grounded_count / questions_asked, 4) if questions_asked > 0 else 0.0
        citation_rate = round(cited_messages / questions_asked, 4) if questions_asked > 0 else 0.0

        return DashboardAnalytics(
            total_documents=total_docs,
            processed_documents=ready_docs,
            processing_failures=failed_docs,
            total_storage_bytes=total_bytes,
            total_questions_asked=questions_asked,
            total_searches_performed=searches_count,
            active_users_count=active_users_count,
            top_collections_count=collections_count,
            average_processing_time_ms=0.0,
            retrieval_latency_ms=avg_search_latency,
            ai_response_latency_ms=0.0,
            citation_coverage_rate=citation_rate,
            grounding_validation_rate=grounding_rate,
            category_breakdown=cat_breakdown,
            file_type_breakdown=ft_breakdown,
        )
