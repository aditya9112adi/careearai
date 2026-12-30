"""Resume ORM model."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.types import PortableJSON


class Resume(Base):
    __tablename__ = "resumes"

    resume_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), index=True, nullable=False
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    parsed_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    structured_profile: Mapped[dict] = mapped_column(PortableJSON, default=dict, nullable=False)
    eval_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    eval_details: Mapped[dict] = mapped_column(PortableJSON, default=dict, nullable=False)
    extraction_method: Mapped[str] = mapped_column(String(60), default="deterministic", nullable=False)
    ocr_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="processed", index=True, nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True, nullable=False
    )

    user = relationship("User", back_populates="resumes")
    recommendations = relationship(
        "Recommendation", back_populates="resume", cascade="all, delete-orphan"
    )
