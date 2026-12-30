"""Administrator endpoints: analytics, users, job roles, skill taxonomy, resources, vector index, logs."""
from __future__ import annotations

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.ai_engine.embeddings.vector_store import role_vector_index
from app.api.deps import require_admin
from app.core.exceptions import ConflictError, NotFoundError
from app.database.session import get_db
from app.models.job_role import JobRole, RoleSkill
from app.models.learning_resource import LearningResource
from app.models.recommendation import AuditLog, Recommendation
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.catalog import (
    JobRoleCreate,
    JobRoleResponse,
    JobRoleUpdate,
    LearningResourceCreate,
    LearningResourceResponse,
    LearningResourceUpdate,
    RoleSkillResponse,
    SkillCreate,
    SkillResponse,
    SkillUpdate,
)
from app.services.audit import record_audit_event

router = APIRouter(prefix="/admin", tags=["Administration"])


def _serialize_role(role: JobRole) -> JobRoleResponse:
    return JobRoleResponse(
        role_id=role.role_id,
        role_title=role.role_title,
        domain=role.domain,
        experience_level=role.experience_level,
        description=role.description,
        prerequisites=role.prerequisites or [],
        faiss_vector_id=role.faiss_vector_id,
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
            for rs in role.role_skills
            if rs.skill
        ],
    )


def _rebuild_index_from_db(db: Session) -> dict:
    roles = (
        db.query(JobRole)
        .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
        .order_by(JobRole.role_id)
        .all()
    )
    meta = role_vector_index.rebuild(roles)
    for role in roles:
        role.faiss_vector_id = role.role_id
    db.commit()
    return meta


@router.get("/analytics")
def get_admin_analytics(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    total_users = db.query(User).count()
    total_candidates = db.query(User).filter(User.role == "candidate").count()
    total_resumes = db.query(Resume).count()
    total_roles = db.query(JobRole).count()
    total_skills = db.query(Skill).count()
    total_resources = db.query(LearningResource).count()
    total_recs = db.query(Recommendation).count()
    avg_eval = db.query(func.avg(Resume.eval_score)).scalar() or 0.0

    roles_by_domain = [
        {"domain": dom, "count": cnt}
        for dom, cnt in db.query(JobRole.domain, func.count(JobRole.role_id))
        .group_by(JobRole.domain)
        .all()
    ]
    top_recommended = [
        {"role_title": title, "recommendations": cnt}
        for title, cnt in db.query(JobRole.role_title, func.count(Recommendation.rec_id))
        .join(Recommendation, Recommendation.role_id == JobRole.role_id)
        .group_by(JobRole.role_title)
        .order_by(func.count(Recommendation.rec_id).desc())
        .limit(6)
        .all()
    ]

    return {
        "counts": {
            "total_users": total_users,
            "total_candidates": total_candidates,
            "total_resumes": total_resumes,
            "total_roles": total_roles,
            "total_skills": total_skills,
            "total_resources": total_resources,
            "total_recommendations": total_recs,
            "avg_resume_score": round(float(avg_eval), 1),
        },
        "roles_by_domain": roles_by_domain,
        "top_recommended_roles": top_recommended,
        "vector_index": role_vector_index.get_status(),
    }


@router.get("/users", response_model=List[UserResponse])
def list_users(
    role: Optional[str] = Query(None),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    return [UserResponse.model_validate(u) for u in q.order_by(User.created_at.desc()).all()]


@router.patch("/users/{user_id}/status")
def toggle_user_status(
    user_id: uuid.UUID,
    is_active: bool = Query(...),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise NotFoundError("User not found.")
    user.is_active = is_active
    db.commit()
    record_audit_event(
        db, "ADMIN_USER_STATUS_CHANGED", user_id=admin.user_id, resource_id=str(user_id), details={"is_active": is_active}
    )
    return {"user_id": str(user.user_id), "is_active": user.is_active}


# --- Job Roles CRUD ---
@router.post("/roles", response_model=JobRoleResponse, status_code=status.HTTP_201_CREATED)
def create_role(
    payload: JobRoleCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    existing = db.query(JobRole).filter(JobRole.role_title.ilike(payload.role_title.strip())).first()
    if existing:
        raise ConflictError("A job role with this title already exists.")

    role = JobRole(
        role_title=payload.role_title.strip(),
        domain=payload.domain.strip(),
        experience_level=payload.experience_level.strip(),
        description=payload.description.strip(),
        prerequisites=payload.prerequisites,
    )
    db.add(role)
    db.flush()
    role.faiss_vector_id = role.role_id

    for sk_in in payload.skills:
        db.add(
            RoleSkill(
                role_id=role.role_id,
                skill_id=sk_in.skill_id,
                req_type=sk_in.req_type,
                priority_weight=sk_in.priority_weight,
                is_foundational=sk_in.is_foundational,
            )
        )
    db.commit()
    _rebuild_index_from_db(db)

    role = (
        db.query(JobRole)
        .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
        .filter(JobRole.role_id == role.role_id)
        .first()
    )
    record_audit_event(
        db, "ADMIN_ROLE_CREATED", user_id=admin.user_id, resource_id=str(role.role_id), details={"role_title": role.role_title}
    )
    return _serialize_role(role)


@router.put("/roles/{role_id}", response_model=JobRoleResponse)
def update_role(
    role_id: int,
    payload: JobRoleUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    role = db.query(JobRole).filter(JobRole.role_id == role_id).first()
    if not role:
        raise NotFoundError("Job role not found.")

    for field in ("role_title", "domain", "experience_level", "description", "prerequisites"):
        val = getattr(payload, field)
        if val is not None:
            setattr(role, field, val)

    if payload.skills is not None:
        db.query(RoleSkill).filter(RoleSkill.role_id == role_id).delete()
        db.flush()
        for sk_in in payload.skills:
            db.add(
                RoleSkill(
                    role_id=role_id,
                    skill_id=sk_in.skill_id,
                    req_type=sk_in.req_type,
                    priority_weight=sk_in.priority_weight,
                    is_foundational=sk_in.is_foundational,
                )
            )
    db.commit()
    _rebuild_index_from_db(db)

    role = (
        db.query(JobRole)
        .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
        .filter(JobRole.role_id == role_id)
        .first()
    )
    record_audit_event(db, "ADMIN_ROLE_UPDATED", user_id=admin.user_id, resource_id=str(role_id))
    return _serialize_role(role)


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(
    role_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    role = db.query(JobRole).filter(JobRole.role_id == role_id).first()
    if not role:
        raise NotFoundError("Job role not found.")
    db.delete(role)
    db.commit()
    _rebuild_index_from_db(db)
    record_audit_event(db, "ADMIN_ROLE_DELETED", user_id=admin.user_id, resource_id=str(role_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Skill Taxonomy CRUD ---
@router.post("/skills", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
def create_skill(
    payload: SkillCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    existing = db.query(Skill).filter(Skill.skill_name.ilike(payload.skill_name.strip())).first()
    if existing:
        raise ConflictError("Skill already exists in taxonomy.")
    sk = Skill(
        skill_name=payload.skill_name.strip(),
        category=payload.category.strip(),
        normalized_alias=[a.strip().lower() for a in payload.normalized_alias if a.strip()],
        description=payload.description,
    )
    db.add(sk)
    db.commit()
    db.refresh(sk)
    record_audit_event(db, "ADMIN_SKILL_CREATED", user_id=admin.user_id, resource_id=str(sk.skill_id))
    return SkillResponse.model_validate(sk)


@router.put("/skills/{skill_id}", response_model=SkillResponse)
def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    sk = db.query(Skill).filter(Skill.skill_id == skill_id).first()
    if not sk:
        raise NotFoundError("Skill not found.")
    for field in ("skill_name", "category", "normalized_alias", "description"):
        val = getattr(payload, field)
        if val is not None:
            setattr(sk, field, val)
    db.commit()
    db.refresh(sk)
    return SkillResponse.model_validate(sk)


@router.delete("/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(
    skill_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    sk = db.query(Skill).filter(Skill.skill_id == skill_id).first()
    if not sk:
        raise NotFoundError("Skill not found.")
    db.delete(sk)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Learning Resources CRUD ---
@router.get("/resources", response_model=List[LearningResourceResponse])
def list_resources(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(LearningResource).options(joinedload(LearningResource.skill)).order_by(LearningResource.res_id.desc()).all()
    return [
        LearningResourceResponse(
            res_id=r.res_id,
            skill_id=r.skill_id,
            skill_name=r.skill.skill_name if r.skill else None,
            title=r.title,
            provider=r.provider,
            resource_type=r.resource_type,
            difficulty_level=r.difficulty_level,
            estimated_hours=r.estimated_hours,
            resource_url=r.resource_url,
            description=r.description,
        )
        for r in rows
    ]


@router.post("/resources", response_model=LearningResourceResponse, status_code=status.HTTP_201_CREATED)
def create_resource(
    payload: LearningResourceCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    res = LearningResource(**payload.model_dump())
    db.add(res)
    db.commit()
    db.refresh(res)
    sk = db.query(Skill).filter(Skill.skill_id == res.skill_id).first()
    return LearningResourceResponse(
        res_id=res.res_id,
        skill_id=res.skill_id,
        skill_name=sk.skill_name if sk else None,
        title=res.title,
        provider=res.provider,
        resource_type=res.resource_type,
        difficulty_level=res.difficulty_level,
        estimated_hours=res.estimated_hours,
        resource_url=res.resource_url,
        description=res.description,
    )


@router.put("/resources/{res_id}", response_model=LearningResourceResponse)
def update_resource(
    res_id: int,
    payload: LearningResourceUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    res = db.query(LearningResource).filter(LearningResource.res_id == res_id).first()
    if not res:
        raise NotFoundError("Learning resource not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(res, k, v)
    db.commit()
    db.refresh(res)
    sk = db.query(Skill).filter(Skill.skill_id == res.skill_id).first()
    return LearningResourceResponse(
        res_id=res.res_id,
        skill_id=res.skill_id,
        skill_name=sk.skill_name if sk else None,
        title=res.title,
        provider=res.provider,
        resource_type=res.resource_type,
        difficulty_level=res.difficulty_level,
        estimated_hours=res.estimated_hours,
        resource_url=res.resource_url,
        description=res.description,
    )


@router.delete("/resources/{res_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource(
    res_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    res = db.query(LearningResource).filter(LearningResource.res_id == res_id).first()
    if not res:
        raise NotFoundError("Learning resource not found.")
    db.delete(res)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Vector Index Management ---
@router.get("/index/status")
def get_index_status(_admin: User = Depends(require_admin)):
    return role_vector_index.get_status()


@router.post("/index/rebuild")
def rebuild_index(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    meta = _rebuild_index_from_db(db)
    record_audit_event(db, "ADMIN_INDEX_REBUILT", user_id=admin.user_id, details=meta)
    return {"status": "rebuilt", **meta}


# --- Audit Logs ---
@router.get("/logs")
def get_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": log.id,
            "user_id": str(log.user_id) if log.user_id else None,
            "event_type": log.event_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "created_at": log.created_at,
        }
        for log in rows
    ]
