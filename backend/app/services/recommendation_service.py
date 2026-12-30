"""Orchestration service for semantic career recommendation, skill-gap, baseline comparison, and re-analysis."""
from __future__ import annotations

from collections import Counter
from typing import Dict, List, Optional, Set

from sqlalchemy.orm import Session, joinedload

from app.ai_engine.career_matching.baselines import benchmark_all_paradigms
from app.ai_engine.embeddings.vector_store import build_candidate_text, role_vector_index
from app.ai_engine.explainability.explainer import generate_explanation
from app.ai_engine.skill_gap.analyzer import analyze_skill_gap
from app.models.job_role import JobRole, RoleSkill
from app.models.recommendation import Recommendation
from app.models.resume import Resume


def _ensure_index(db: Session) -> List[JobRole]:
    roles = (
        db.query(JobRole)
        .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
        .order_by(JobRole.role_id)
        .all()
    )
    status = role_vector_index.get_status()
    if not status.get("index_present") or status.get("indexed_count") != len(roles):
        role_vector_index.rebuild(roles)
    return roles


def compute_market_frequencies(roles: List[JobRole]) -> Dict[int, float]:
    """Compute normalized prevalence market_freq(s) across all curated job roles."""
    total_roles = max(len(roles), 1)
    counts: Counter[int] = Counter()
    for role in roles:
        seen_in_role: Set[int] = set()
        for link in role.role_skills or []:
            if link.skill_id not in seen_in_role:
                counts[link.skill_id] += 1
                seen_in_role.add(link.skill_id)
    return {sid: round(cnt / total_roles, 4) for sid, cnt in counts.items()}


def generate_recommendations_for_resume(
    db: Session,
    resume: Resume,
    top_k: int = 8,
    domain: Optional[str] = None,
) -> List[Recommendation]:
    roles = _ensure_index(db)
    if not roles:
        return []

    roles_by_id = {r.role_id: r for r in roles}
    profile = resume.structured_profile or {}
    candidate_text = build_candidate_text(profile)
    if not candidate_text:
        return []

    market_freq = compute_market_frequencies(roles)
    benchmark = benchmark_all_paradigms(profile, roles)
    baseline_by_role = {row["role_id"]: row for row in benchmark["rows"]}

    search_k = len(roles) if domain else min(max(top_k, 1), len(roles))
    hits = role_vector_index.search(candidate_text, top_k=search_k)
    status = role_vector_index.get_status()
    match_source = f"{status.get('embedding_backend', 'tfidf_l2')} + {status.get('vector_index_backend', 'numpy_cosine')}"

    candidate_skills: Set[str] = {
        str(s.get("skill_name"))
        for s in (profile.get("skills") or [])
        if isinstance(s, dict) and s.get("skill_name")
    }

    db.query(Recommendation).filter(Recommendation.resume_id == resume.resume_id).delete()
    db.flush()

    results: List[Recommendation] = []
    for hit in hits:
        role = roles_by_id.get(hit.role_id)
        if not role:
            continue
        if domain and role.domain.lower() != domain.lower():
            continue

        gap = analyze_skill_gap(candidate_skills, role.role_skills, market_freq_by_skill_id=market_freq)
        b_row = baseline_by_role.get(role.role_id, {})
        xai = generate_explanation(
            role_title=role.role_title,
            profile=profile,
            gap_summary=gap,
            cosine_score=hit.cosine_score,
            match_source=match_source,
            role_id=role.role_id,
            baseline_scores={
                "keyword_overlap_pct": b_row.get("keyword_overlap", 0.0),
                "tfidf_cosine_pct": b_row.get("tfidf_cosine", 0.0),
                "bm25_normalized_pct": b_row.get("bm25_normalized", 0.0),
                "semantic_pct": b_row.get("semantic_score", round(hit.cosine_score * 100, 1)),
            },
        )
        rec = Recommendation(
            resume_id=resume.resume_id,
            role_id=role.role_id,
            cosine_score=round(hit.cosine_score, 4),
            match_source=match_source,
            gap_summary=gap,
            xai_reasons=xai,
        )
        db.add(rec)
        results.append(rec)
        if len(results) >= top_k:
            break

    db.commit()
    for rec in results:
        db.refresh(rec)
    return results


def serialize_recommendation(rec: Recommendation, role: JobRole) -> dict:
    return {
        "rec_id": rec.rec_id,
        "resume_id": rec.resume_id,
        "role_id": rec.role_id,
        "role_title": role.role_title,
        "domain": role.domain,
        "experience_level": role.experience_level,
        "role_description": role.description,
        "cosine_score": round(float(rec.cosine_score), 4),
        "match_percentage": round(float(rec.cosine_score) * 100, 1),
        "match_source": rec.match_source,
        "score_label": "Semantic Match Score",
        "gap_summary": rec.gap_summary or {},
        "xai_reasons": rec.xai_reasons or {},
        "generated_at": rec.generated_at,
    }
