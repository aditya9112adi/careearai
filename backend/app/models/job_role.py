"""JobRole and RoleSkill ORM models."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.types import PortableJSON


class JobRole(Base):
    __tablename__ = "job_roles"

    role_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_title: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    experience_level: Mapped[str] = mapped_column(String(60), default="Mid-Level", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    prerequisites: Mapped[list] = mapped_column(PortableJSON, default=list, nullable=False)
    faiss_vector_id: Mapped[int | None] = mapped_column(Integer, unique=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    role_skills = relationship("RoleSkill", back_populates="role", cascade="all, delete-orphan")
    recommendations = relationship(
        "Recommendation", back_populates="role", cascade="all, delete-orphan"
    )


class RoleSkill(Base):
    __tablename__ = "role_skills"
    __table_args__ = (UniqueConstraint("role_id", "skill_id", name="uq_role_skill"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("job_roles.role_id", ondelete="CASCADE"), index=True, nullable=False
    )
    skill_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("skills.skill_id", ondelete="CASCADE"), index=True, nullable=False
    )
    req_type: Mapped[str] = mapped_column(String(20), default="REQUIRED", nullable=False)
    priority_weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    is_foundational: Mapped[bool] = mapped_column(default=False, nullable=False)

    role = relationship("JobRole", back_populates="role_skills")
    skill = relationship("Skill", back_populates="role_links")
