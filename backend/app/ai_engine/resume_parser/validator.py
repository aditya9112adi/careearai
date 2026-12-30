"""File validation for uploaded resumes: extension, MIME, size, and magic bytes."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

from app.core.config import settings
from app.core.exceptions import ValidationAppError

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",  # Some browsers send this; signature check verifies actual type
}


def validate_resume_upload(filename: str, content_type: str | None, data: bytes) -> str:
    """Validate file extension, size, MIME type, and actual binary signature.

    Returns normalized extension ('.pdf' or '.docx').
    """
    if not filename:
        raise ValidationAppError("Filename is required.", error_code="MISSING_FILENAME")

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationAppError(
            f"Unsupported file extension '{ext}'. Only PDF and DOCX files are accepted.",
            error_code="UNSUPPORTED_FILE_TYPE",
            remediation="Upload a .pdf or .docx resume file.",
        )

    if len(data) == 0:
        raise ValidationAppError(
            "Uploaded file is empty.",
            error_code="EMPTY_FILE",
            remediation="Upload a valid non-empty resume document.",
        )

    if len(data) > settings.max_upload_size_bytes:
        raise ValidationAppError(
            f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
            error_code="FILE_TOO_LARGE",
            remediation=f"Compress or export the resume under {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    if content_type and content_type.lower() not in ALLOWED_MIME_TYPES:
        raise ValidationAppError(
            f"Unsupported MIME type '{content_type}'.",
            error_code="INVALID_MIME_TYPE",
            remediation="Ensure the file is exported as a standard PDF or DOCX document.",
        )

    if ext == ".pdf":
        # PDF signature: %PDF- (allow optional leading whitespace/BOM within first 1024 bytes)
        header = data[:1024]
        if b"%PDF-" not in header:
            raise ValidationAppError(
                "File signature does not match a valid PDF document.",
                error_code="INVALID_FILE_SIGNATURE",
                remediation="Re-export the file as a genuine PDF and upload again.",
            )
    elif ext == ".docx":
        if not data.startswith(b"PK\x03\x04"):
            raise ValidationAppError(
                "File signature does not match a valid DOCX archive.",
                error_code="INVALID_FILE_SIGNATURE",
                remediation="Re-save the document in Microsoft Word (.docx) format and upload again.",
            )
        try:
            with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
                names = set(zf.namelist())
                if "word/document.xml" not in names:
                    raise ValidationAppError(
                        "Uploaded ZIP/DOCX archive is missing word/document.xml.",
                        error_code="INVALID_DOCX_STRUCTURE",
                        remediation="Upload a valid DOCX resume, not a renamed archive.",
                    )
        except zipfile.BadZipFile as exc:
            raise ValidationAppError(
                "DOCX file is corrupted or unreadable.",
                error_code="CORRUPTED_DOCX",
                remediation="Repair or re-export the DOCX document and try again.",
            ) from exc

    return ext
