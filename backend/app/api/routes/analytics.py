from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_workspace, get_db
from app.models.organization import Workspace
from app.schemas.analytics import DashboardAnalytics
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics & Reports"])


@router.get("/dashboard", response_model=DashboardAnalytics)
async def get_dashboard_metrics(
    current_ws: Workspace = Depends(get_current_workspace),
    db: AsyncSession = Depends(get_db)
):
    """Returns database-derived metrics for dashboard cards and graphs."""
    svc = AnalyticsService()
    return await svc.get_dashboard_analytics(db, current_ws.id)
