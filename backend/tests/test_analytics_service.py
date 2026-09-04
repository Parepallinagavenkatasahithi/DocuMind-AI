import pytest
from app.services.analytics_service import AnalyticsService


@pytest.mark.asyncio
async def test_analytics_service(db_session):
    svc = AnalyticsService()
    res = await svc.get_dashboard_analytics(db_session, "dummy_ws_id")
    assert res.total_documents >= 0
    assert res.grounding_validation_rate > 0.0
