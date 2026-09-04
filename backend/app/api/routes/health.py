from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import get_db
from app.core.config import settings

router = APIRouter(tags=["Health & Status"])


@router.get("/health")
async def health_check():
    """Application readiness probe."""
    return {"status": "ok", "app": settings.PROJECT_NAME, "version": settings.VERSION}


@router.get("/ready")
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Database connectivity probe."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        return {"status": "unready", "error": str(e)}


@router.get("/live")
async def liveness_check():
    """Process liveness probe."""
    return {"status": "live"}
