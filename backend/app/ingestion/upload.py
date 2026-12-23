import os
import re
import uuid
from typing import Tuple

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings
from app.models.document import DocumentFileType

ALLOWED_EXTENSIONS = {
    ".pdf": DocumentFileType.PDF,
    ".docx": DocumentFileType.DOCX,
    ".txt": DocumentFileType.TXT,
    ".xlsx": DocumentFileType.XLSX,
    ".csv": DocumentFileType.CSV,
}

MAX_FILE_SIZE_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

_MAGIC_PREFIXES = {
    DocumentFileType.PDF: (b"%PDF-",),
    DocumentFileType.DOCX: (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
    DocumentFileType.XLSX: (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
}


def sanitize_filename(filename: str) -> str:
    """Sanitizes file name against path traversal and dangerous characters."""
    base_name = os.path.basename(filename)
    sanitized = re.sub(r"[^a-zA-Z0-9_.-]", "_", base_name)
    return sanitized if sanitized else "uploaded_document"


def validate_uploaded_file(file: UploadFile) -> Tuple[str, DocumentFileType]:
    """Validates uploaded file extension and filename safety."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a valid filename.",
        )

    sanitized = sanitize_filename(file.filename)
    ext = os.path.splitext(sanitized)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed types: {list(ALLOWED_EXTENSIONS.keys())}",
        )

    file_type = ALLOWED_EXTENSIONS[ext]
    return sanitized, file_type


def validate_file_content(file_type: DocumentFileType, file_size: int, head: bytes) -> None:
    """Rejects empty files and spoofed binary magic headers."""
    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    expected_prefixes = _MAGIC_PREFIXES.get(file_type)
    if expected_prefixes and not any(head.startswith(prefix) for prefix in expected_prefixes):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File content does not match expected {file_type.value} format.",
        )


async def save_uploaded_file(file: UploadFile, workspace_id: str) -> Tuple[str, str, int]:
    """Saves uploaded file securely to workspace storage directory with content checks."""
    sanitized_name, file_type = validate_uploaded_file(file)

    workspace_storage_dir = os.path.join(settings.STORAGE_DIR, workspace_id)
    os.makedirs(workspace_storage_dir, exist_ok=True)

    unique_filename = f"{uuid.uuid4()}_{sanitized_name}"
    file_path = os.path.join(workspace_storage_dir, unique_filename)

    file_size = 0
    head = b""
    try:
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(8192):
                if len(head) < 16:
                    head += chunk[: 16 - len(head)]
                file_size += len(chunk)
                if file_size > MAX_FILE_SIZE_BYTES:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB}MB.",
                    )
                buffer.write(chunk)
        validate_file_content(file_type, file_size, head)
    except Exception:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass
        raise

    return sanitized_name, file_path, file_size
