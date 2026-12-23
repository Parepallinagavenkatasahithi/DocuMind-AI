import time

import pytest

from app.models.document import Document, DocumentFileType
from app.models.organization import Organization, Workspace
from app.services.job_tracker import list_document_jobs, record_processing_job


@pytest.mark.asyncio
async def test_processing_job_tracker_records_duration(db_session):
    org = Organization(name="Job Org", slug="job-org")
    db_session.add(org)
    await db_session.flush()
    ws = Workspace(organization_id=org.id, name="Main", slug="main")
    db_session.add(ws)
    await db_session.flush()
    doc = Document(
        workspace_id=ws.id,
        title="Doc",
        filename="d.txt",
        file_path="/tmp/d.txt",
        file_type=DocumentFileType.TXT,
        file_size_bytes=10,
        file_hash="h1",
    )
    db_session.add(doc)
    await db_session.flush()

    t0 = time.perf_counter()
    job = await record_processing_job(db_session, doc.id, ws.id, "READY", t0)
    await db_session.commit()

    assert job.execution_time_ms >= 0.0
    jobs = await list_document_jobs(db_session, doc.id, ws.id)
    assert len(jobs) == 1 and jobs[0].status == "READY"
