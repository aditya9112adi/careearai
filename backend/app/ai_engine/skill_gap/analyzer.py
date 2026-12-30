"""Skill-gap analysis engine with PriorityScore(s) and market frequency weighting."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

RELATED_SKILLS: Dict[str, Set[str]] = {
    "Spring Boot": {"Java", "Spring Framework", "REST APIs"},
    "Spring Framework": {"Java", "Spring Boot"},
    "Django": {"Python", "Flask", "FastAPI", "REST APIs"},
    "FastAPI": {"Python", "Flask", "Django", "REST APIs"},
    "Flask": {"Python", "Django", "FastAPI", "REST APIs"},
    "React": {"JavaScript", "TypeScript", "Angular", "Vue.js", "HTML/CSS"},
    "Angular": {"TypeScript", "JavaScript", "React", "Vue.js"},
    "Next.js": {"React", "JavaScript", "TypeScript", "Node.js"},
    "Node.js": {"JavaScript", "TypeScript", "Express.js", "REST APIs"},
    "Express.js": {"Node.js", "JavaScript", "REST APIs"},
    "Kubernetes": {"Docker", "Linux", "AWS", "CI/CD"},
    "Docker": {"Linux", "Kubernetes", "CI/CD"},
    "Terraform": {"AWS", "Azure", "Google Cloud Platform", "Docker", "CI/CD"},
    "AWS": {"Azure", "Google Cloud Platform", "Docker", "Linux"},
    "Azure": {"AWS", "Google Cloud Platform", "Docker", "Linux"},
    "Google Cloud Platform": {"AWS", "Azure", "Docker", "Linux"},
    "PostgreSQL": {"SQL", "MySQL", "Database Optimization"},
    "MySQL": {"SQL", "PostgreSQL"},
    "Database Optimization": {"SQL", "PostgreSQL", "MySQL"},
    "PyTorch": {"TensorFlow", "Machine Learning", "Deep Learning", "Python"},
    "TensorFlow": {"PyTorch", "Machine Learning", "Deep Learning", "Python"},
    "scikit-learn": {"Python", "Machine Learning", "Pandas", "NumPy"},
    "Deep Learning": {"Machine Learning", "PyTorch", "TensorFlow", "Python"},
    "Natural Language Processing": {"Machine Learning", "Deep Learning", "Python", "PyTorch"},
    "CI/CD": {"Git", "Docker", "GitHub Actions", "Jenkins", "Linux"},
    "Microservices": {"REST APIs", "Docker", "Spring Boot", "Kubernetes"},
    "Apache Spark": {"Python", "SQL", "ETL Pipelines", "Data Warehousing"},
    "Apache Airflow": {"Python", "ETL Pipelines", "SQL"},
    "ETL Pipelines": {"SQL", "Python", "Data Warehousing", "Pandas"},
    "Data Warehousing": {"SQL", "PostgreSQL", "ETL Pipelines"},
    "Tableau": {"Power BI", "SQL", "Data Visualization"},
    "Power BI": {"Tableau", "SQL", "Data Visualization"},
    "Network Security": {"Cybersecurity", "Linux", "SIEM"},
    "SIEM": {"Cybersecurity", "Network Security", "Linux"},
    "Penetration Testing": {"Cybersecurity", "Network Security", "Linux"},
}


def analyze_skill_gap(
    candidate_skill_names: Set[str],
    role_skill_links: List[Any],
    market_freq_by_skill_id: Optional[Dict[int, float]] = None,
) -> Dict[str, Any]:
    """Classify role skills and compute PriorityScore(s) = w_type * deficit * market_freq(s)."""
    lower_to_canonical = {s.lower(): s for s in candidate_skill_names}
    freq_map = market_freq_by_skill_id or {}

    matrix: List[Dict[str, Any]] = []
    matched: List[str] = []
    partial: List[str] = []
    missing: List[str] = []

    weighted_earned = 0.0
    weighted_total = 0.0
    required_total = 0
    required_matched = 0

    for link in role_skill_links:
        skill = getattr(link, "skill", None)
        if not skill:
            continue
        name = skill.skill_name
        category = skill.category
        req_type = link.req_type  # REQUIRED | PREFERRED
        weight = float(link.priority_weight)
        is_foundational = bool(getattr(link, "is_foundational", False))
        m_freq = float(freq_map.get(skill.skill_id, 0.25))

        weighted_total += weight
        if req_type == "REQUIRED":
            required_total += 1

        w_type = 1.0 if req_type == "REQUIRED" else 0.5
        related_evidence: List[str] = []

        if name.lower() in lower_to_canonical:
            classification = "MATCHED"
            deficit = 0.0
            explanation = f"Explicit evidence found for '{name}' in your resume profile."
            matched.append(name)
            weighted_earned += weight
            if req_type == "REQUIRED":
                required_matched += 1
        else:
            related_evidence = [
                r for r in RELATED_SKILLS.get(name, set()) if r.lower() in lower_to_canonical
            ]
            if related_evidence:
                classification = "PARTIALLY MATCHED"
                deficit = 0.5
                explanation = (
                    f"No direct mention of '{name}', but transferable foundation found in: "
                    f"{', '.join(related_evidence[:3])}."
                )
                partial.append(name)
                weighted_earned += weight * 0.45
            else:
                classification = "MISSING"
                deficit = 1.0
                explanation = f"Insufficient evidence for '{name}' in the uploaded resume."
                missing.append(name)

        priority_score = round(w_type * deficit * m_freq, 4)

        matrix.append(
            {
                "skill_id": skill.skill_id,
                "skill_name": name,
                "category": category,
                "req_type": req_type,
                "classification": classification,
                "priority_weight": weight,
                "is_foundational": is_foundational,
                "market_freq": round(m_freq, 3),
                "priority_score": priority_score,
                "related_evidence": related_evidence,
                "explanation": explanation,
            }
        )

    cls_order = {"MISSING": 0, "PARTIALLY MATCHED": 1, "MATCHED": 2}
    matrix.sort(
        key=lambda row: (
            0 if row["req_type"] == "REQUIRED" else 1,
            cls_order.get(row["classification"], 3),
            -row["priority_score"],
            -row["priority_weight"],
        )
    )

    readiness_score = round((weighted_earned / weighted_total) * 100, 1) if weighted_total > 0 else 0.0
    required_coverage_pct = round((required_matched / required_total) * 100, 1) if required_total > 0 else 0.0

    return {
        "matched": matched,
        "partially_matched": partial,
        "missing": missing,
        "matched_count": len(matched),
        "partial_count": len(partial),
        "missing_count": len(missing),
        "required_total": required_total,
        "required_matched": required_matched,
        "required_coverage_pct": required_coverage_pct,
        "weighted_readiness_pct": readiness_score,
        "matrix": matrix,
    }
