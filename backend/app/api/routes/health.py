import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Health & Status"])


@router.get("/health")
async def health_check():
    """Application health probe."""
    return {"status": "ok", "app": settings.PROJECT_NAME, "version": settings.VERSION}


@router.get("/ready")
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Database connectivity readiness probe."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception:
        logger.exception("Database readiness probe failed.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable.",
        )


@router.get("/live")
async def liveness_check():
    """Process liveness probe."""
    return {"status": "live"}
