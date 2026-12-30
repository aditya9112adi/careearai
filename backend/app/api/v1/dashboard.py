"""Candidate dashboard aggregation endpoint (100% live DB metrics)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.recommendation import AuditLog, Bookmark, Recommendation, UserProgress
from app.models.resume import Resume
from app.models.user import User
from app.services.recommendation_service import serialize_recommendation

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/candidate")
def get_candidate_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.user_id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )
    latest_resume = resumes[0] if resumes else None

    if not latest_resume:
        return {
            "has_resume": False,
            "stats": {
                "resume_completeness": 0,
                "detected_skills": 0,
                "recommended_careers": 0,
                "skills_to_improve": 0,
                "completed_resources": 0,
                "bookmarks_count": db.query(Bookmark).filter(Bookmark.user_id == current_user.user_id).count(),
            },
            "latest_resume": None,
            "top_recommendations": [],
            "skill_distribution": [],
            "match_gap_chart": [],
            "recent_activities": [],
        }

    profile = latest_resume.structured_profile or {}
    skills_by_cat = profile.get("skills_by_category") or {}
    skill_distribution = [
        {"category": cat, "count": len(items)} for cat, items in skills_by_cat.items()
    ]

    recs = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role))
        .filter(Recommendation.resume_id == latest_resume.resume_id)
        .order_by(Recommendation.cosine_score.desc())
        .all()
    )
    top_recs = [serialize_recommendation(r, r.role) for r in recs[:6]]

    top_gap = top_recs[0]["gap_summary"] if top_recs else {}
    match_gap_chart = [
        {
            "role": (r["role_title"][:18] + "…" if len(r["role_title"]) > 18 else r["role_title"]),
            "Matched": r["gap_summary"].get("matched_count", 0),
            "Partial": r["gap_summary"].get("partial_count", 0),
            "Missing": r["gap_summary"].get("missing_count", 0),
        }
        for r in top_recs[:5]
    ]

    completed_resources = (
        db.query(UserProgress)
        .filter(UserProgress.user_id == current_user.user_id, UserProgress.status == "completed")
        .count()
    )
    bookmarks_count = (
        db.query(Bookmark).filter(Bookmark.user_id == current_user.user_id).count()
    )
    logs = (
        db.query(AuditLog)
        .filter(AuditLog.user_id == current_user.user_id)
        .order_by(AuditLog.created_at.desc())
        .limit(8)
        .all()
    )

    return {
        "has_resume": True,
        "stats": {
            "resume_completeness": round(float(latest_resume.eval_score), 1),
            "detected_skills": len(profile.get("skills") or []),
            "recommended_careers": len(recs),
            "skills_to_improve": int(top_gap.get("missing_count", 0) + top_gap.get("partial_count", 0)),
            "completed_resources": completed_resources,
            "bookmarks_count": bookmarks_count,
        },
        "latest_resume": {
            "resume_id": str(latest_resume.resume_id),
            "original_filename": latest_resume.original_filename,
            "eval_score": latest_resume.eval_score,
            "version_number": latest_resume.version_number,
            "ocr_required": latest_resume.ocr_required,
            "extraction_method": latest_resume.extraction_method,
            "uploaded_at": latest_resume.uploaded_at,
            "suggestions": (latest_resume.eval_details or {}).get("suggestions", [])[:4],
        },
        "top_recommendations": top_recs,
        "skill_distribution": skill_distribution,
        "match_gap_chart": match_gap_chart,
        "recent_activities": [
            {
                "id": log.id,
                "event_type": log.event_type,
                "details": log.details,
                "created_at": log.created_at,
            }
            for log in logs
        ],
    }
