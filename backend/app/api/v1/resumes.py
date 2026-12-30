"""Resume upload, parsing, evaluation, profile editing, history, comparison, and advisory report API."""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, Response, UploadFile, status
from sqlalchemy.orm import Session, joinedload

from app.ai_engine.evaluation.evaluator import evaluate_resume_profile
from app.ai_engine.resume_parser.extractor import extract_document
from app.ai_engine.resume_parser.validator import validate_resume_upload
from app.ai_engine.skill_extraction.normalizer import build_structured_profile
from app.api.deps import get_current_user
from app.core.config import settings
from app.core.exceptions import ForbiddenError, NotFoundError
from app.database.session import get_db
from app.models.recommendation import Recommendation
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.user import User
from app.schemas.resume import (
    ResumeDetailResponse,
    ResumeProfileUpdateRequest,
    ResumeSummaryResponse,
)
from app.services.audit import record_audit_event
from app.services.recommendation_service import (
    generate_recommendations_for_resume,
    serialize_recommendation,
)
from app.services.report_generator import generate_advisory_pdf

router = APIRouter(prefix="/resumes", tags=["Resumes"])


def _get_owned_resume(db: Session, resume_id: uuid.UUID, user: User) -> Resume:
    resume = db.query(Resume).filter(Resume.resume_id == resume_id).first()
    if not resume:
        raise NotFoundError("Resume not found.")
    if resume.user_id != user.user_id and user.role != "admin":
        raise ForbiddenError("You do not have access to this resume.")
    return resume


@router.post("/upload", response_model=ResumeDetailResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = await file.read()
    ext = validate_resume_upload(file.filename or "", file.content_type, data)

    # Extract text safely (including spatial multi-column PDF support & SHA-256)
    extracted = extract_document(data, ext)
    taxonomy_skills = db.query(Skill).all()
    structured, method = build_structured_profile(
        extracted.text,
        taxonomy_skills,
        ocr_required=extracted.ocr_required,
        layout_mode=extracted.layout_mode,
    )
    structured["file_sha256"] = extracted.sha256
    eval_details = evaluate_resume_profile(structured, extracted.text)

    # Persist file using UUID filename to prevent path traversal and collisions
    storage_dir = settings.resume_storage_path
    stored_name = f"{uuid.uuid4()}{ext}"
    stored_path = (storage_dir / stored_name).resolve()
    stored_path.write_bytes(data)

    prev_count = db.query(Resume).filter(Resume.user_id == current_user.user_id).count()

    resume = Resume(
        user_id=current_user.user_id,
        original_filename=Path(file.filename or f"resume{ext}").name[:255],
        file_path=str(stored_path),
        mime_type=file.content_type or ("application/pdf" if ext == ".pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        file_size=len(data),
        parsed_text=extracted.text,
        structured_profile=structured,
        eval_score=float(eval_details.get("overall_score", 0.0)),
        eval_details=eval_details,
        extraction_method=method,
        ocr_required=extracted.ocr_required,
        status="ocr_required" if extracted.ocr_required else "processed",
        version_number=prev_count + 1,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    # Automatically run career recommendations when selectable text is available
    if not extracted.ocr_required and structured.get("skills"):
        generate_recommendations_for_resume(db, resume, top_k=10)

    record_audit_event(
        db,
        "RESUME_UPLOADED",
        user_id=current_user.user_id,
        resource_id=str(resume.resume_id),
        details={
            "ext": ext,
            "size_bytes": len(data),
            "ocr_required": extracted.ocr_required,
            "eval_score": resume.eval_score,
            "skills_detected": len(structured.get("skills") or []),
            "extraction_method": method,
        },
    )
    return ResumeDetailResponse.model_validate(resume)


@router.get("", response_model=List[ResumeSummaryResponse])
def list_my_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.user_id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )
    return [ResumeSummaryResponse.model_validate(r) for r in rows]


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
def get_resume(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _get_owned_resume(db, resume_id, current_user)
    return ResumeDetailResponse.model_validate(resume)


@router.get("/{resume_id}/eval")
def get_resume_evaluation(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _get_owned_resume(db, resume_id, current_user)
    return {
        "resume_id": str(resume.resume_id),
        "original_filename": resume.original_filename,
        "eval_score": resume.eval_score,
        "ocr_required": resume.ocr_required,
        "extraction_method": resume.extraction_method,
        "evaluation": resume.eval_details,
    }


@router.put("/{resume_id}/profile", response_model=ResumeDetailResponse)
def update_resume_profile(
    resume_id: uuid.UUID,
    payload: ResumeProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _get_owned_resume(db, resume_id, current_user)
    updated_profile = dict(payload.structured_profile)

    # Recompute skills_by_category if skills edited
    skills_list = updated_profile.get("skills") or []
    by_cat = {}
    for sk in skills_list:
        if isinstance(sk, dict) and sk.get("skill_name"):
            by_cat.setdefault(sk.get("category") or "Technical Domains", []).append(sk["skill_name"])
    updated_profile["skills_by_category"] = by_cat
    updated_profile["ocr_required"] = False

    resume.structured_profile = updated_profile
    resume.eval_details = evaluate_resume_profile(updated_profile, resume.parsed_text)
    resume.eval_score = float(resume.eval_details.get("overall_score", 0.0))
    resume.ocr_required = False
    resume.status = "processed"
    db.commit()
    db.refresh(resume)

    generate_recommendations_for_resume(db, resume, top_k=10)
    record_audit_event(
        db,
        "RESUME_PROFILE_UPDATED",
        user_id=current_user.user_id,
        resource_id=str(resume.resume_id),
        details={"eval_score": resume.eval_score},
    )
    return ResumeDetailResponse.model_validate(resume)


@router.get("/compare/{old_id}/{new_id}")
def compare_resume_versions(
    old_id: uuid.UUID,
    new_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    old_r = _get_owned_resume(db, old_id, current_user)
    new_r = _get_owned_resume(db, new_id, current_user)

    old_skills = {s.get("skill_name") for s in (old_r.structured_profile or {}).get("skills", []) if isinstance(s, dict)}
    new_skills = {s.get("skill_name") for s in (new_r.structured_profile or {}).get("skills", []) if isinstance(s, dict)}

    old_recs = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role))
        .filter(Recommendation.resume_id == old_r.resume_id)
        .all()
    )
    new_recs = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role))
        .filter(Recommendation.resume_id == new_r.resume_id)
        .all()
    )
    old_map = {r.role_id: r for r in old_recs}
    new_map = {r.role_id: r for r in new_recs}
    shared_roles = sorted(set(old_map.keys()) | set(new_map.keys()))

    role_deltas = []
    for rid in shared_roles:
        o = old_map.get(rid)
        n = new_map.get(rid)
        role_title = (n or o).role.role_title
        old_score = round((o.cosine_score * 100), 1) if o else 0.0
        new_score = round((n.cosine_score * 100), 1) if n else 0.0
        old_ready = float((o.gap_summary or {}).get("weighted_readiness_pct", 0.0)) if o else 0.0
        new_ready = float((n.gap_summary or {}).get("weighted_readiness_pct", 0.0)) if n else 0.0
        role_deltas.append(
            {
                "role_id": rid,
                "role_title": role_title,
                "old_match_pct": old_score,
                "new_match_pct": new_score,
                "match_delta": round(new_score - old_score, 1),
                "old_readiness_pct": old_ready,
                "new_readiness_pct": new_ready,
                "readiness_delta": round(new_ready - old_ready, 1),
            }
        )
    role_deltas.sort(key=lambda x: x["new_match_pct"], reverse=True)

    return {
        "previous": ResumeSummaryResponse.model_validate(old_r),
        "current": ResumeSummaryResponse.model_validate(new_r),
        "eval_score_delta": round(new_r.eval_score - old_r.eval_score, 1),
        "newly_acquired_skills": sorted(new_skills - old_skills),
        "removed_skills": sorted(old_skills - new_skills),
        "retained_skills": sorted(old_skills & new_skills),
        "role_deltas": role_deltas[:8],
    }


@router.get("/{resume_id}/report")
def download_advisory_report(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _get_owned_resume(db, resume_id, current_user)
    recs = (
        db.query(Recommendation)
        .options(joinedload(Recommendation.role))
        .filter(Recommendation.resume_id == resume.resume_id)
        .order_by(Recommendation.cosine_score.desc())
        .all()
    )
    serialized = [serialize_recommendation(r, r.role) for r in recs]
    pdf_bytes = generate_advisory_pdf(
        candidate_name=current_user.full_name,
        resume_filename=resume.original_filename,
        eval_score=resume.eval_score,
        eval_details=resume.eval_details or {},
        recommendations=serialized,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="career_advisory_{resume.version_number}.pdf"'
        },
    )


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = _get_owned_resume(db, resume_id, current_user)
    fp = Path(resume.file_path)
    if fp.exists():
        try:
            fp.unlink()
        except OSError:
            pass
    db.delete(resume)
    db.commit()
    record_audit_event(
        db, "RESUME_DELETED", user_id=current_user.user_id, resource_id=str(resume_id)
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
