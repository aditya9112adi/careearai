"""Personalized learning roadmap and progress tracking endpoints."""
from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.ai_engine.learning_recommendation.roadmap import build_learning_roadmap
from app.api.deps import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError
from app.database.session import get_db
from app.models.learning_resource import LearningResource
from app.models.recommendation import Recommendation, UserProgress
from app.models.user import User
from app.schemas.resume import ProgressToggleRequest

router = APIRouter(prefix="/learning", tags=["Learning & Roadmaps"])


@router.get("/roadmap/{rec_id}")
def get_roadmap(
    rec_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role), joinedload(Recommendation.resume))
        .filter(Recommendation.rec_id == rec_id)
        .first()
    )
    if not rec:
        raise NotFoundError("Recommendation not found.")
    if rec.resume.user_id != current_user.user_id and current_user.role != "admin":
        raise ForbiddenError("You do not have access to this roadmap.")

    gap = rec.gap_summary or {}
    skill_ids = [int(r["skill_id"]) for r in (gap.get("matrix") or []) if "skill_id" in r]
    resources = (
        db.query(LearningResource)
        .filter(LearningResource.skill_id.in_(skill_ids))
        .order_by(LearningResource.difficulty_level, LearningResource.res_id)
        .all()
        if skill_ids
        else []
    )
    by_skill = defaultdict(list)
    for res in resources:
        by_skill[res.skill_id].append(res)

    progress_rows = (
        db.query(UserProgress)
        .filter(UserProgress.user_id == current_user.user_id, UserProgress.status == "completed")
        .all()
    )
    completed_res_ids = {p.res_id for p in progress_rows if p.res_id is not None}
    completed_skill_ids = {p.skill_id for p in progress_rows if p.item_type == "SKILL" and p.skill_id is not None}

    roadmap = build_learning_roadmap(gap, by_skill, completed_res_ids, completed_skill_ids)
    return {
        "rec_id": str(rec.rec_id),
        "role_id": rec.role_id,
        "role_title": rec.role.role_title,
        "domain": rec.role.domain,
        "cosine_score": rec.cosine_score,
        "match_percentage": round(rec.cosine_score * 100, 1),
        **roadmap,
    }


@router.get("/progress")
def get_my_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(UserProgress)
        .filter(UserProgress.user_id == current_user.user_id)
        .order_by(UserProgress.completed_at.desc())
        .all()
    )
    return [
        {
            "id": p.id,
            "item_type": p.item_type,
            "skill_id": p.skill_id,
            "res_id": p.res_id,
            "status": p.status,
            "completed_at": p.completed_at,
        }
        for p in rows
    ]


@router.post("/progress")
def toggle_progress(
    payload: ProgressToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(UserProgress).filter(
        UserProgress.user_id == current_user.user_id,
        UserProgress.item_type == payload.item_type,
    )
    if payload.item_type == "RESOURCE":
        query = query.filter(UserProgress.res_id == payload.res_id)
    else:
        query = query.filter(UserProgress.skill_id == payload.skill_id)

    existing = query.first()
    if payload.status == "not_started":
        if existing:
            db.delete(existing)
            db.commit()
        return {"status": "not_started", "item_type": payload.item_type}

    if existing:
        existing.status = payload.status
        existing.completed_at = datetime.now(timezone.utc)
        db.commit()
        return {"id": existing.id, "status": existing.status, "item_type": existing.item_type}

    item = UserProgress(
        user_id=current_user.user_id,
        item_type=payload.item_type,
        skill_id=payload.skill_id,
        res_id=payload.res_id,
        status=payload.status,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "status": item.status, "item_type": item.item_type}
