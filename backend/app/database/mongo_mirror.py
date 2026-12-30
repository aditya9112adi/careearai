"""Helpers to serialize and sync ORM records into MongoDB Atlas collections."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Dict

from sqlalchemy.orm import Session, joinedload

from app.database.mongo import ensure_mongo_indexes, get_mongo_db
from app.models.job_role import JobRole, RoleSkill
from app.models.learning_resource import LearningResource
from app.models.recommendation import AuditLog, Bookmark, Recommendation, UserProgress
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.user import User

logger = logging.getLogger(__name__)


def _iso(val: Any) -> Any:
    if isinstance(val, datetime):
        return val.isoformat()
    return val


def mirror_audit_log(log: AuditLog) -> None:
    db = get_mongo_db()
    if db is None:
        return
    try:
        db.audit_logs.insert_one(
            {
                "id": log.id,
                "user_id": str(log.user_id) if log.user_id else None,
                "event_type": log.event_type,
                "resource_id": log.resource_id,
                "details": log.details or {},
                "created_at": _iso(log.created_at),
            }
        )
    except Exception as exc:
        logger.warning("Failed to mirror audit log to MongoDB Atlas: %s", type(exc).__name__)


def sync_all_to_mongo(sql_db: Session) -> Dict[str, int]:
    """Upsert all collections from SQL session into MongoDB Atlas."""
    mongo_db = get_mongo_db()
    if mongo_db is None:
        raise RuntimeError("MongoDB Atlas is not configured. Set DATABASE_PROVIDER=mongodb and MONGODB_URI.")

    ensure_mongo_indexes(mongo_db)
    counts: Dict[str, int] = {}

    users = sql_db.query(User).all()
    for u in users:
        mongo_db.users.update_one(
            {"user_id": str(u.user_id)},
            {
                "$set": {
                    "user_id": str(u.user_id),
                    "full_name": u.full_name,
                    "email": u.email,
                    "password_hash": u.password_hash,
                    "role": u.role,
                    "headline": u.headline,
                    "location": u.location,
                    "bio": u.bio,
                    "is_active": u.is_active,
                    "created_at": _iso(u.created_at),
                    "updated_at": _iso(u.updated_at),
                }
            },
            upsert=True,
        )
    counts["users"] = len(users)

    skills = sql_db.query(Skill).all()
    for s in skills:
        mongo_db.skills.update_one(
            {"skill_id": s.skill_id},
            {
                "$set": {
                    "skill_id": s.skill_id,
                    "skill_name": s.skill_name,
                    "category": s.category,
                    "normalized_alias": s.normalized_alias or [],
                    "description": s.description,
                }
            },
            upsert=True,
        )
    counts["skills"] = len(skills)

    roles = (
        sql_db.query(JobRole)
        .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
        .all()
    )
    for r in roles:
        mongo_db.job_roles.update_one(
            {"role_id": r.role_id},
            {
                "$set": {
                    "role_id": r.role_id,
                    "role_title": r.role_title,
                    "domain": r.domain,
                    "experience_level": r.experience_level,
                    "description": r.description,
                    "prerequisites": r.prerequisites or [],
                    "faiss_vector_id": r.faiss_vector_id,
                    "skills": [
                        {
                            "skill_id": rs.skill_id,
                            "skill_name": rs.skill.skill_name if rs.skill else None,
                            "category": rs.skill.category if rs.skill else None,
                            "req_type": rs.req_type,
                            "priority_weight": rs.priority_weight,
                            "is_foundational": rs.is_foundational,
                        }
                        for rs in r.role_skills
                    ],
                    "created_at": _iso(r.created_at),
                    "updated_at": _iso(r.updated_at),
                }
            },
            upsert=True,
        )
    counts["job_roles"] = len(roles)

    resources = sql_db.query(LearningResource).all()
    for res in resources:
        mongo_db.learning_resources.update_one(
            {"res_id": res.res_id},
            {
                "$set": {
                    "res_id": res.res_id,
                    "skill_id": res.skill_id,
                    "title": res.title,
                    "provider": res.provider,
                    "resource_type": res.resource_type,
                    "difficulty_level": res.difficulty_level,
                    "estimated_hours": res.estimated_hours,
                    "resource_url": res.resource_url,
                    "description": res.description,
                }
            },
            upsert=True,
        )
    counts["learning_resources"] = len(resources)

    resumes = sql_db.query(Resume).all()
    for rm in resumes:
        mongo_db.resumes.update_one(
            {"resume_id": str(rm.resume_id)},
            {
                "$set": {
                    "resume_id": str(rm.resume_id),
                    "user_id": str(rm.user_id),
                    "original_filename": rm.original_filename,
                    "file_path": rm.file_path,
                    "mime_type": rm.mime_type,
                    "file_size": rm.file_size,
                    "parsed_text": rm.parsed_text,
                    "structured_profile": rm.structured_profile or {},
                    "eval_score": rm.eval_score,
                    "eval_details": rm.eval_details or {},
                    "extraction_method": rm.extraction_method,
                    "ocr_required": rm.ocr_required,
                    "status": rm.status,
                    "version_number": rm.version_number,
                    "uploaded_at": _iso(rm.uploaded_at),
                }
            },
            upsert=True,
        )
    counts["resumes"] = len(resumes)

    recs = sql_db.query(Recommendation).all()
    for rc in recs:
        mongo_db.recommendations.update_one(
            {"rec_id": str(rc.rec_id)},
            {
                "$set": {
                    "rec_id": str(rc.rec_id),
                    "resume_id": str(rc.resume_id),
                    "role_id": rc.role_id,
                    "cosine_score": rc.cosine_score,
                    "match_source": rc.match_source,
                    "gap_summary": rc.gap_summary or {},
                    "xai_reasons": rc.xai_reasons or {},
                    "generated_at": _iso(rc.generated_at),
                }
            },
            upsert=True,
        )
    counts["recommendations"] = len(recs)

    progress_rows = sql_db.query(UserProgress).all()
    for p in progress_rows:
        mongo_db.user_progress.update_one(
            {"id": p.id},
            {
                "$set": {
                    "id": p.id,
                    "user_id": str(p.user_id),
                    "skill_id": p.skill_id,
                    "res_id": p.res_id,
                    "item_type": p.item_type,
                    "status": p.status,
                    "completed_at": _iso(p.completed_at),
                }
            },
            upsert=True,
        )
    counts["user_progress"] = len(progress_rows)

    bookmarks = sql_db.query(Bookmark).all()
    for bm in bookmarks:
        mongo_db.bookmarks.update_one(
            {
                "user_id": str(bm.user_id),
                "item_type": bm.item_type,
                "item_id": bm.item_id,
            },
            {
                "$set": {
                    "id": bm.id,
                    "user_id": str(bm.user_id),
                    "item_type": bm.item_type,
                    "item_id": bm.item_id,
                    "created_at": _iso(bm.created_at),
                }
            },
            upsert=True,
        )
    counts["bookmarks"] = len(bookmarks)

    logs = sql_db.query(AuditLog).all()
    for lg in logs:
        mongo_db.audit_logs.update_one(
            {"id": lg.id},
            {
                "$set": {
                    "id": lg.id,
                    "user_id": str(lg.user_id) if lg.user_id else None,
                    "event_type": lg.event_type,
                    "resource_id": lg.resource_id,
                    "details": lg.details or {},
                    "created_at": _iso(lg.created_at),
                }
            },
            upsert=True,
        )
    counts["audit_logs"] = len(logs)

    return counts
