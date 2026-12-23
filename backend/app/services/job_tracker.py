import time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import ProcessingJob


async def record_processing_job(
    db: AsyncSession,
    document_id: str,
    workspace_id: str,
    status: str,
    started_at: float,
    error_message: str | None = None,
    job_type: str = "DOCUMENT_INGESTION",
) -> ProcessingJob:
    """Persists a ProcessingJob telemetry row with elapsed duration in milliseconds."""
    elapsed_ms = round((time.perf_counter() - started_at) * 1000.0, 2)
    job = ProcessingJob(
        document_id=document_id,
        workspace_id=workspace_id,
        job_type=job_type,
        status=status,
        attempts=1,
        error_message=error_message,
        execution_time_ms=elapsed_ms,
    )
    db.add(job)
    await db.flush()
    return job


async def list_document_jobs(db: AsyncSession, document_id: str, workspace_id: str):
    stmt = (
        select(ProcessingJob)
        .where(ProcessingJob.document_id == document_id, ProcessingJob.workspace_id == workspace_id)
        .order_by(ProcessingJob.created_at.desc())
    )
    return (await db.execute(stmt)).scalars().all()
