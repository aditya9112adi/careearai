"""Career recommendation, skill-gap, and role comparison endpoints."""
from __future__ import annotations

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.ai_engine.career_matching.baselines import benchmark_all_paradigms, run_pii_invariance_check
from app.api.deps import get_current_user
from app.core.exceptions import ForbiddenError, NotFoundError
from app.database.session import get_db
from app.models.job_role import JobRole, RoleSkill
from app.models.recommendation import Recommendation
from app.models.resume import Resume
from app.models.user import User
from app.schemas.catalog import JobRoleResponse, RoleSkillResponse
from app.schemas.resume import CompareRolesRequest, RecommendationResponse, RecommendRequest
from app.services.audit import record_audit_event
from app.services.recommendation_service import (
    _ensure_index,
    generate_recommendations_for_resume,
    serialize_recommendation,
)

router = APIRouter(prefix="/careers", tags=["Careers & Recommendations"])


@router.get("/roles", response_model=List[JobRoleResponse])
def list_public_roles(
    domain: Optional[str] = Query(None),
    experience_level: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(JobRole).options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
    if domain:
        query = query.filter(JobRole.domain.ilike(domain))
    if experience_level:
        query = query.filter(JobRole.experience_level.ilike(experience_level))
    if q:
        query = query.filter(JobRole.role_title.ilike(f"%{q}%"))
    roles = query.order_by(JobRole.role_title).all()

    return [
        JobRoleResponse(
            role_id=r.role_id,
            role_title=r.role_title,
            domain=r.domain,
            experience_level=r.experience_level,
            description=r.description,
            prerequisites=r.prerequisites or [],
            faiss_vector_id=r.faiss_vector_id,
            skills=[
                RoleSkillResponse(
                    id=rs.id,
                    skill_id=rs.skill_id,
                    skill_name=rs.skill.skill_name,
                    category=rs.skill.category,
                    req_type=rs.req_type,
                    priority_weight=rs.priority_weight,
                    is_foundational=rs.is_foundational,
                )
                for rs in r.role_skills
                if rs.skill
            ],
        )
        for r in roles
    ]


@router.post("/recommend", response_model=List[RecommendationResponse])
def recommend_careers(
    payload: RecommendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.resume_id == payload.resume_id).first()
    if not resume:
        raise NotFoundError("Resume not found.")
    if resume.user_id != current_user.user_id and current_user.role != "admin":
        raise ForbiddenError("You do not have access to this resume.")

    recs = generate_recommendations_for_resume(
        db, resume, top_k=payload.top_k, domain=payload.domain
    )
    role_ids = [r.role_id for r in recs]
    roles_by_id = {
        r.role_id: r for r in db.query(JobRole).filter(JobRole.role_id.in_(role_ids)).all()
    }
    record_audit_event(
        db,
        "RECOMMENDATIONS_GENERATED",
        user_id=current_user.user_id,
        resource_id=str(resume.resume_id),
        details={"count": len(recs), "top_k": payload.top_k, "domain": payload.domain},
    )
    return [serialize_recommendation(r, roles_by_id[r.role_id]) for r in recs if r.role_id in roles_by_id]


@router.get("/recommendations/resume/{resume_id}", response_model=List[RecommendationResponse])
def get_recommendations_for_resume(
    resume_id: uuid.UUID,
    domain: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0.0, le=100.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.resume_id == resume_id).first()
    if not resume:
        raise NotFoundError("Resume not found.")
    if resume.user_id != current_user.user_id and current_user.role != "admin":
        raise ForbiddenError("You do not have access to this resume.")

    recs = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role))
        .filter(Recommendation.resume_id == resume_id)
        .order_by(Recommendation.cosine_score.desc())
        .all()
    )
    out = []
    for rec in recs:
        if domain and rec.role.domain.lower() != domain.lower():
            continue
        if min_score is not None and (rec.cosine_score * 100.0) < min_score:
            continue
        out.append(serialize_recommendation(rec, rec.role))
    return out


@router.get("/recommendations/{rec_id}", response_model=RecommendationResponse)
def get_recommendation_detail(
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
        raise ForbiddenError("You do not have access to this recommendation.")
    return serialize_recommendation(rec, rec.role)


@router.post("/compare")
def compare_roles(
    payload: CompareRolesRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.resume_id == payload.resume_id).first()
    if not resume:
        raise NotFoundError("Resume not found.")
    if resume.user_id != current_user.user_id and current_user.role != "admin":
        raise ForbiddenError("You do not have access to this resume.")

    recs = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role))
        .filter(
            Recommendation.resume_id == payload.resume_id,
            Recommendation.role_id.in_(payload.role_ids),
        )
        .all()
    )
    return {
        "resume_id": str(payload.resume_id),
        "roles": [serialize_recommendation(r, r.role) for r in recs],
    }


@router.get("/benchmark/{resume_id}")
def benchmark_resume_matching(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run multi-paradigm retrieval benchmark (Semantic vs Keyword vs TF-IDF vs BM25) & PII invariance audit."""
    resume = db.query(Resume).filter(Resume.resume_id == resume_id).first()
    if not resume:
        raise NotFoundError("Resume not found.")
    if resume.user_id != current_user.user_id and current_user.role != "admin":
        raise ForbiddenError("You do not have access to this resume.")

    roles = _ensure_index(db)
    profile = resume.structured_profile or {}
    benchmark = benchmark_all_paradigms(profile, roles)
    pii_invariance = run_pii_invariance_check(profile, roles)
    return {
        "resume_id": str(resume.resume_id),
        "original_filename": resume.original_filename,
        "pii_audit": profile.get("pii_audit") or {},
        "pii_invariance_check": pii_invariance,
        **benchmark,
    }
