"""Explainable AI module: Leave-One-Out Vector Perturbation (SHAP-style) + LIME surrogate + Rule Rationales."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np

from app.ai_engine.embeddings.vector_store import build_candidate_text, role_vector_index


def _compute_vector_perturbation_shap(
    profile: Dict[str, Any],
    role_id: int,
    base_cosine: float,
) -> List[Dict[str, Any]]:
    """Compute genuine marginal cosine similarity delta f(C) - f(C \\ {skill}) for top candidate skills."""
    skills = [s for s in (profile.get("skills") or []) if isinstance(s, dict) and s.get("skill_name")]
    if not skills or not role_vector_index.get_status().get("index_present"):
        return []

    attributions: List[Dict[str, Any]] = []
    for sk in skills[:12]:
        name = sk["skill_name"]
        ablated = dict(profile)
        ablated["skills"] = [s for s in skills if s.get("skill_name") != name]
        ablated_text = build_candidate_text(ablated)
        if not ablated_text:
            continue
        hits = role_vector_index.search(ablated_text, top_k=25)
        hit_score = next((h.cosine_score for h in hits if h.role_id == role_id), 0.0)
        delta = round((base_cosine - hit_score) * 100.0, 2)
        attributions.append({"skill_name": name, "marginal_delta_pct": delta})

    attributions.sort(key=lambda x: abs(x["marginal_delta_pct"]), reverse=True)
    return attributions[:8]


def _compute_lime_surrogate(
    profile: Dict[str, Any],
    role_id: int,
    base_cosine: float,
) -> List[Dict[str, Any]]:
    """Fit a lightweight LIME-style local linear surrogate over sparse skill perturbations."""
    skills = [s["skill_name"] for s in (profile.get("skills") or []) if isinstance(s, dict) and s.get("skill_name")][:8]
    if len(skills) < 2 or not role_vector_index.get_status().get("index_present"):
        return []

    rng = np.random.default_rng(42)
    n_samples = 18
    X = np.ones((n_samples, len(skills)), dtype=np.float32)
    y = np.zeros(n_samples, dtype=np.float32)
    weights = np.ones(n_samples, dtype=np.float32)
    y[0] = base_cosine

    for i in range(1, n_samples):
        mask = rng.integers(0, 2, size=len(skills))
        if mask.sum() == 0:
            mask[0] = 1
        X[i] = mask
        subset_skills = [
            s for s in (profile.get("skills") or [])
            if isinstance(s, dict) and s.get("skill_name") in {skills[j] for j in range(len(skills)) if mask[j] == 1}
        ]
        p_copy = dict(profile)
        p_copy["skills"] = subset_skills
        txt = build_candidate_text(p_copy)
        hits = role_vector_index.search(txt, top_k=25)
        y[i] = next((h.cosine_score for h in hits if h.role_id == role_id), 0.0)
        dist = 1.0 - (mask.sum() / len(skills))
        weights[i] = float(np.exp(-(dist ** 2) / 0.25))

    # Weighted ridge regression (ridge lambda=0.05) for local linear coefficients
    W = np.diag(weights)
    XtWX = X.T @ W @ X + 0.05 * np.eye(len(skills))
    coef = np.linalg.solve(XtWX, X.T @ W @ (y - y.mean()))
    surrogate = [
        {"skill_name": skills[j], "lime_weight_pct": round(float(coef[j]) * 100.0, 2)}
        for j in range(len(skills))
    ]
    surrogate.sort(key=lambda x: abs(x["lime_weight_pct"]), reverse=True)
    return surrogate[:6]


def generate_explanation(
    role_title: str,
    profile: Dict[str, Any],
    gap_summary: Dict[str, Any],
    cosine_score: float,
    match_source: str,
    role_id: Optional[int] = None,
    baseline_scores: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    matrix = gap_summary.get("matrix") or []
    matched = gap_summary.get("matched") or []
    partial = gap_summary.get("partially_matched") or []
    missing_required = [r for r in matrix if r["req_type"] == "REQUIRED" and r["classification"] == "MISSING"]
    missing_preferred = [r for r in matrix if r["req_type"] == "PREFERRED" and r["classification"] == "MISSING"]

    matched_lower = {s.lower() for s in matched}
    supporting_projects: List[Dict[str, Any]] = []
    for proj in (profile.get("projects") or []):
        overlap = [t for t in (proj.get("technologies") or []) if t.lower() in matched_lower]
        if overlap:
            supporting_projects.append({"title": proj.get("title"), "matching_skills": overlap})

    positive_reasons: List[str] = []
    if matched:
        positive_reasons.append(f"Direct evidence for {len(matched)} target skill(s): {', '.join(matched[:5])}.")
    if partial:
        positive_reasons.append(f"Transferable foundation for {len(partial)} related skill(s): {', '.join(partial[:4])}.")
    if supporting_projects:
        titles = ", ".join(p["title"] for p in supporting_projects[:2])
        positive_reasons.append(f"Relevant project experience demonstrated in: {titles}.")
    if not positive_reasons:
        positive_reasons.append(
            f"Semantic text similarity ({round(cosine_score * 100, 1)}%) between your resume and {role_title}."
        )

    improvement_areas: List[Dict[str, Any]] = []
    total_weight = sum(float(r.get("priority_weight", 1.0)) for r in matrix) or 1.0
    for row in (missing_required + missing_preferred)[:6]:
        potential_gain = round((float(row["priority_weight"]) / total_weight) * 100, 1)
        improvement_areas.append(
            {
                "skill_name": row["skill_name"],
                "req_type": row["req_type"],
                "priority_score": row.get("priority_score", 0.0),
                "estimated_readiness_gain_pct": potential_gain,
                "reason": row["explanation"],
            }
        )

    feature_contributions: List[Dict[str, Any]] = []
    for row in matrix:
        w = float(row.get("priority_weight", 1.0))
        share = (w / total_weight) * 100.0
        if row["classification"] == "MATCHED":
            impact = round(share, 2)
        elif row["classification"] == "PARTIALLY MATCHED":
            impact = round(share * 0.45, 2)
        else:
            impact = round(-share, 2)
        feature_contributions.append(
            {
                "feature": row["skill_name"],
                "req_type": row["req_type"],
                "status": row["classification"],
                "impact_pct": impact,
            }
        )
    feature_contributions.sort(key=lambda x: abs(x["impact_pct"]), reverse=True)

    shap_deltas = _compute_vector_perturbation_shap(profile, role_id, cosine_score) if role_id is not None else []
    lime_surrogate = _compute_lime_surrogate(profile, role_id, cosine_score) if role_id is not None else []

    return {
        "explanation_source": "hybrid_perturbation_shap_lime_and_rules",
        "model_note": (
            f"Semantic match computed via {match_source}. Leave-One-Out marginal deltas (SHAP-style) and "
            "LIME surrogate weights are computed over actual vector perturbations; weight impacts derive from role skill weights."
        ),
        "summary": (
            f"{role_title} achieved a {round(cosine_score * 100, 1)}% semantic match score "
            f"with {gap_summary.get('weighted_readiness_pct', 0)}% weighted skill readiness."
        ),
        "positive_reasons": positive_reasons,
        "supporting_projects": supporting_projects,
        "improvement_areas": improvement_areas,
        "feature_contributions": feature_contributions[:12],
        "shap_attributions": shap_deltas,
        "lime_surrogate": lime_surrogate,
        "baseline_scores": baseline_scores or {},
    }
