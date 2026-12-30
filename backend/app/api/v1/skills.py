"""Skill taxonomy read endpoints (public/candidate accessible)."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.skill import Skill
from app.schemas.catalog import SkillResponse

router = APIRouter(prefix="/skills", tags=["Skill Taxonomy"])


@router.get("", response_model=List[SkillResponse])
def list_skills(
    category: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Skill)
    if category:
        query = query.filter(Skill.category.ilike(category))
    if q:
        query = query.filter(Skill.skill_name.ilike(f"%{q}%"))
    rows = query.order_by(Skill.category, Skill.skill_name).all()
    return [SkillResponse.model_validate(r) for r in rows]
