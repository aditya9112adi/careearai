"""Evidence-based resume completeness and quality evaluation engine."""
from __future__ import annotations

import re
from typing import Any, Dict, List

METRIC_RE = re.compile(r"\b\d+\s*%|\b\d+x\b|\$\d+|\b\d+\+?\s*(users|requests|clients|ms|seconds|hours|days)\b", re.I)


def evaluate_resume_profile(profile: Dict[str, Any], raw_text: str = "") -> Dict[str, Any]:
    """Compute explainable completeness score (0-100) across 7 sections."""
    if profile.get("ocr_required"):
        return {
            "overall_score": 0.0,
            "section_scores": {},
            "missing_sections": [
                "personal_info",
                "summary",
                "skills",
                "education",
                "experience",
                "projects",
                "certifications",
            ],
            "weak_descriptions": [],
            "suggestions": [
                "This document appears to be scanned or image-based. Upload a text-selectable PDF or DOCX resume."
            ],
            "scoring_formula": "No selectable text extracted; evaluation paused pending OCR.",
            "technical_skill_count": 0,
            "project_quality_score": 0,
        }

    personal = profile.get("personal_info") or {}
    summary = (profile.get("summary") or "").strip()
    skills = profile.get("skills") or []
    education = profile.get("education") or []
    experience = profile.get("experience") or []
    projects = profile.get("projects") or []
    certifications = profile.get("certifications") or []

    # Weights sum to 100
    # Personal Info: 15 | Summary: 10 | Skills: 25 | Education: 12 | Experience: 18 | Projects: 15 | Certifications: 5
    personal_pts = 0.0
    for field, pts in (("full_name", 4.5), ("email", 4.5), ("phone", 3.5), ("location", 2.5)):
        if personal.get(field):
            personal_pts += pts

    summary_pts = 0.0
    if summary:
        wc = len(summary.split())
        summary_pts = 10.0 if 20 <= wc <= 120 else (6.5 if wc >= 8 else 3.5)

    skills_pts = min(25.0, len(skills) * 2.5)
    categories_covered = len(profile.get("skills_by_category") or {})
    if categories_covered >= 3 and skills_pts < 25.0:
        skills_pts = min(25.0, skills_pts + 2.5)

    edu_pts = 0.0
    if education:
        edu_pts = 8.0
        if any(e.get("degree") and e.get("institution") for e in education):
            edu_pts = 12.0

    exp_pts = 0.0
    if experience:
        resp_count = sum(len(e.get("responsibilities") or []) for e in experience)
        exp_pts = min(18.0, 6.0 + len(experience) * 3.0 + min(6.0, resp_count * 1.2))

    proj_pts = 0.0
    proj_quality = 0
    if projects:
        has_tech = sum(1 for p in projects if p.get("technologies"))
        has_metrics = sum(1 for p in projects if p.get("achievements") or METRIC_RE.search(p.get("description") or ""))
        proj_pts = min(15.0, 4.0 + len(projects) * 2.5 + has_tech * 2.0 + has_metrics * 2.5)
        proj_quality = min(100, int(round((proj_pts / 15.0) * 100)))

    cert_pts = min(5.0, len(certifications) * 2.5)

    section_scores = {
        "personal_info": {"score": round(personal_pts, 1), "max": 15, "pct": round(personal_pts / 15 * 100)},
        "summary": {"score": round(summary_pts, 1), "max": 10, "pct": round(summary_pts / 10 * 100)},
        "skills": {"score": round(skills_pts, 1), "max": 25, "pct": round(skills_pts / 25 * 100)},
        "education": {"score": round(edu_pts, 1), "max": 12, "pct": round(edu_pts / 12 * 100)},
        "experience": {"score": round(exp_pts, 1), "max": 18, "pct": round(exp_pts / 18 * 100)},
        "projects": {"score": round(proj_pts, 1), "max": 15, "pct": round(proj_pts / 15 * 100)},
        "certifications": {"score": round(cert_pts, 1), "max": 5, "pct": round(cert_pts / 5 * 100)},
    }

    overall = round(
        personal_pts + summary_pts + skills_pts + edu_pts + exp_pts + proj_pts + cert_pts, 1
    )

    missing_sections: List[str] = []
    if not summary:
        missing_sections.append("summary")
    if not skills:
        missing_sections.append("skills")
    if not education:
        missing_sections.append("education")
    if not experience:
        missing_sections.append("experience")
    if not projects:
        missing_sections.append("projects")
    if not certifications:
        missing_sections.append("certifications")

    weak_descriptions: List[str] = []
    suggestions: List[str] = []

    if personal.get("needs_verification"):
        suggestions.append(
            f"Confirm or add missing contact details: {', '.join(personal['needs_verification'])}."
        )
    if not summary:
        suggestions.append("Add a concise 2–3 sentence professional summary highlighting your target role and core strengths.")
    elif len(summary.split()) < 15:
        weak_descriptions.append("Professional summary is too brief to capture your strengths.")
        suggestions.append("Expand your professional summary to 20–80 words with concrete domain keywords.")

    if len(skills) < 5:
        suggestions.append("Add more verified technical skills supported by your coursework, projects, or work experience.")
    elif categories_covered < 2:
        suggestions.append("Group skills across languages, frameworks, and technical domains for balanced coverage.")

    if not experience:
        suggestions.append("Include internships, freelance work, or relevant lab/open-source experience.")
    elif not METRIC_RE.search(raw_text):
        weak_descriptions.append("Work experience and projects lack measurable outcomes.")
        suggestions.append("Quantify achievements using metrics (e.g., latency reduced by 30%, 5K+ active users).")

    if not projects:
        suggestions.append("Add 2–3 technical projects listing the problem solved, technologies used, and outcomes.")
    else:
        for p in projects:
            if len((p.get("description") or "").split()) < 10:
                weak_descriptions.append(f"Project '{p.get('title')}' has a very short description.")

    if not certifications:
        suggestions.append("Consider adding relevant industry certifications (e.g., AWS, Azure, Google, Oracle, Cisco).")

    if not suggestions:
        suggestions.append("Your resume has strong structural completeness. Focus on closing role-specific skill gaps.")

    return {
        "overall_score": min(100.0, overall),
        "section_scores": section_scores,
        "missing_sections": missing_sections,
        "weak_descriptions": weak_descriptions,
        "suggestions": suggestions,
        "scoring_formula": (
            "Weighted sum: Personal Info (15) + Summary (10) + Technical Skills (25) + "
            "Education (12) + Experience (18) + Projects (15) + Certifications (5)."
        ),
        "technical_skill_count": len(skills),
        "categories_covered": categories_covered,
        "project_quality_score": proj_quality,
    }
