import logging
import os

import pytest
from httpx import AsyncClient
from sqlalchemy import select

from app.api.routes.documents import _safe_remove_storage_file
from app.core.config import BASE_DIR, DEFAULT_SECRET_KEY, Settings, settings
from app.models.document import Document, DocumentVersion


def test_storage_dir_is_anchored_to_base_dir():
    cfg = Settings(STORAGE_DIR="./custom_storage")
    assert os.path.isabs(cfg.STORAGE_DIR)
    assert cfg.STORAGE_DIR == os.path.abspath(os.path.join(BASE_DIR, "./custom_storage"))


def test_production_default_secret_key_logs_warning(caplog):
    with caplog.at_level(logging.WARNING):
        Settings(ENVIRONMENT="production", SECRET_KEY=DEFAULT_SECRET_KEY)
    assert any("SECRET_KEY" in rec.message for rec in caplog.records)


def test_safe_remove_blocks_outside_storage_dir(tmp_path):
    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("do not delete")
    assert _safe_remove_storage_file(str(outside_file)) is False
    assert outside_file.exists()


@pytest.mark.asyncio
async def test_delete_document_cleans_up_all_version_files(client: AsyncClient, db_session):
    await client.post(
        "/api/auth/register",
        json={
            "email": "cleanup@documind.ai",
            "password": "password123",
            "full_name": "Cleanup User",
            "organization_name": "Cleanup Org",
        },
    )
    token = (
        await client.post(
            "/api/auth/login", json={"email": "cleanup@documind.ai", "password": "password123"}
        )
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    upload = await client.post(
        "/api/documents/upload",
        files={"file": ("v2.txt", b"latest version content", "text/plain")},
        headers=headers,
    )
    assert upload.status_code == 201
    doc_id = upload.json()["id"]

    doc = (await db_session.execute(select(Document).where(Document.id == doc_id))).scalar_one()
    old_ver_path = os.path.join(settings.STORAGE_DIR, doc.workspace_id, f"old_{doc_id}.txt")
    os.makedirs(os.path.dirname(old_ver_path), exist_ok=True)
    with open(old_ver_path, "w", encoding="utf-8") as f:
        f.write("old version")

    db_session.add(
        DocumentVersion(
            document_id=doc.id,
            version_number=2,
            filename="old.txt",
            file_path=old_ver_path,
            file_hash="abc",
            file_size_bytes=11,
        )
    )
    await db_session.commit()

    assert os.path.exists(doc.file_path)
    assert os.path.exists(old_ver_path)

    del_resp = await client.delete(f"/api/documents/{doc_id}", headers=headers)
    assert del_resp.status_code == 200
    assert not os.path.exists(doc.file_path)
    assert not os.path.exists(old_ver_path)
