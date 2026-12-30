"""Skill taxonomy ORM model."""
from __future__ import annotations

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.types import PortableJSON


class Skill(Base):
    __tablename__ = "skills"

    skill_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    skill_name: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    normalized_alias: Mapped[list] = mapped_column(PortableJSON, default=list, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    role_links = relationship("RoleSkill", back_populates="skill", cascade="all, delete-orphan")
    learning_resources = relationship(
        "LearningResource", back_populates="skill", cascade="all, delete-orphan"
    )
