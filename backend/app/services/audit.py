"""Audit logging helper (never logs PII or resume text)."""
from __future__ import annotations

import uuid
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.database.mongo_mirror import mirror_audit_log
from app.models.recommendation import AuditLog


def record_audit_event(
    db: Session,
    event_type: str,
    *,
    user_id: Optional[uuid.UUID] = None,
    resource_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    log = AuditLog(
        user_id=user_id,
        event_type=event_type,
        resource_id=resource_id,
        details=details or {},
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    mirror_audit_log(log)
