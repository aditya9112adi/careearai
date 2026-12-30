"""Canonical skill extraction, ambiguous-token disambiguation, alias normalization, and profile builder."""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional, Sequence

import httpx

from app.ai_engine.resume_parser.extractor import redact_pii_text
from app.core.config import settings

logger = logging.getLogger(__name__)

BUILTIN_ALIASES: Dict[str, str] = {
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "tf": "TensorFlow",
    "tf2": "TensorFlow",
    "tensorflow 2": "TensorFlow",
    "pg": "PostgreSQL",
    "postgres": "PostgreSQL",
    "psql": "PostgreSQL",
    "js": "JavaScript",
    "ts": "TypeScript",
    "py": "Python",
    "node": "Node.js",
    "nodejs": "Node.js",
    "reactjs": "React",
    "react.js": "React",
    "nextjs": "Next.js",
    "angularjs": "Angular",
    "vuejs": "Vue.js",
    "k8s": "Kubernetes",
    "aws cloud": "AWS",
    "amazon web services": "AWS",
    "gcp": "Google Cloud Platform",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "nlp": "Natural Language Processing",
    "ci cd": "CI/CD",
    "cicd": "CI/CD",
    "rest": "REST APIs",
    "restful": "REST APIs",
    "restful api": "REST APIs",
    "rest api": "REST APIs",
    "springboot": "Spring Boot",
    "spring-boot": "Spring Boot",
    "dotnet": ".NET",
    "csharp": "C#",
    "cpp": "C++",
    "mongo": "MongoDB",
    "mysql db": "MySQL",
    "powerbi": "Power BI",
}

AMBIGUOUS_SINGLE_TOKENS = {"go", "r"}
GO_CONTEXT_RE = re.compile(r"(?:\bGo\s*(?:lang|programming|developer|microservices|gin|fiber)\b|\bgolang\b|,\s*Go\b|\bGo\s*,)", re.I)

SECTION_HEADERS = {
    "summary": re.compile(r"^(professional\s+)?(summary|profile|objective|about(\s+me)?)\s*:?$", re.I),
    "skills": re.compile(r"^(technical\s+)?(skills|competencies|technologies|tech\s+stack|tools)\s*:?$", re.I),
    "experience": re.compile(r"^(work\s+|professional\s+)?(experience|employment(\s+history)?|career\s+history)\s*:?$", re.I),
    "projects": re.compile(r"^(key\s+|academic\s+|personal\s+|selected\s+)?projects?\s*:?$", re.I),
    "education": re.compile(r"^(education|academic(\s+background)?|qualifications?)\s*:?$", re.I),
    "certifications": re.compile(r"^(certifications?|licenses?\s*(&|and)?\s*certifications?|credentials?)\s*:?$", re.I),
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,4}\)?[\s.-]?)\d{3,4}[\s.-]?\d{3,4}")
YEAR_RE = re.compile(r"\b(19[89]\d|20[0-3]\d)\b")
DEGREE_RE = re.compile(
    r"\b(B\.?Tech|M\.?Tech|B\.?E\.?|M\.?E\.?|B\.?Sc\.?|M\.?Sc\.?|BCA|MCA|MBA|Ph\.?D\.?|Bachelor(?:'s)?|Master(?:'s)?)\b",
    re.I,
)


def _skill_regex(term: str) -> re.Pattern[str]:
    escaped = re.escape(term)
    return re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.I)


def build_alias_lookup(taxonomy_skills: Sequence[Any]) -> Dict[str, Dict[str, Any]]:
    lookup: Dict[str, Dict[str, Any]] = {}
    for sk in taxonomy_skills:
        info = {
            "skill_id": sk.skill_id,
            "skill_name": sk.skill_name,
            "category": sk.category,
        }
        lookup[sk.skill_name.lower()] = info
        for alias in (sk.normalized_alias or []):
            if isinstance(alias, str) and alias.strip():
                lookup[alias.strip().lower()] = info
    return lookup


def extract_canonical_skills(text: str, taxonomy_skills: Sequence[Any]) -> List[Dict[str, Any]]:
    if not text:
        return []
    alias_lookup = build_alias_lookup(taxonomy_skills)
    found: Dict[str, Dict[str, Any]] = {}

    terms = sorted(alias_lookup.keys(), key=len, reverse=True)
    for term in terms:
        if len(term) < 2 and term not in {"c", "r"}:
            continue
        if term in AMBIGUOUS_SINGLE_TOKENS:
            if term == "go" and not GO_CONTEXT_RE.search(text):
                continue
            if term == "r" and not re.search(r"(?:\bR\s+(?:programming|studio|language)\b|,\s*R\b|\bR\s*,)", text):
                continue
        pattern = _skill_regex(term)
        if pattern.search(text):
            meta = alias_lookup[term]
            canonical = meta["skill_name"]
            if canonical not in found:
                found[canonical] = {
                    "skill_id": meta["skill_id"],
                    "skill_name": canonical,
                    "category": meta["category"],
                    "matched_term": term,
                }

    for alias, canonical_name in BUILTIN_ALIASES.items():
        if canonical_name in found:
            continue
        if canonical_name.lower() in alias_lookup:
            pattern = _skill_regex(alias)
            if pattern.search(text):
                meta = alias_lookup[canonical_name.lower()]
                found[canonical_name] = {
                    "skill_id": meta["skill_id"],
                    "skill_name": meta["skill_name"],
                    "category": meta["category"],
                    "matched_term": alias,
                }

    return list(found.values())


def split_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        clean_header = re.sub(r"[:\-_|]+$", "", line).strip()
        matched_section = None
        if len(clean_header) <= 45:
            for sec_name, regex in SECTION_HEADERS.items():
                if regex.match(clean_header):
                    matched_section = sec_name
                    break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return sections


def _extract_personal_info(text: str, header_lines: List[str]) -> Dict[str, Any]:
    email_match = EMAIL_RE.search(text)
    phone_match = PHONE_RE.search(text)
    full_name: Optional[str] = None
    location: Optional[str] = None

    for line in header_lines[:5]:
        if EMAIL_RE.search(line) or PHONE_RE.search(line) or "linkedin" in line.lower() or "github" in line.lower():
            continue
        if 2 <= len(line.split()) <= 5 and not any(ch.isdigit() for ch in line):
            full_name = line.strip(" -|,")
            break

    for line in header_lines[:6]:
        if "," in line and not EMAIL_RE.search(line):
            parts = [p.strip() for p in line.split("|")]
            for p in parts:
                if "," in p and len(p) <= 60 and not PHONE_RE.search(p):
                    location = p
                    break
            if location:
                break

    needs_verification: List[str] = []
    if not full_name:
        needs_verification.append("full_name")
    if not email_match:
        needs_verification.append("email")
    if not phone_match:
        needs_verification.append("phone")

    return {
        "full_name": full_name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "location": location,
        "needs_verification": needs_verification,
    }


def _extract_education(lines: List[str]) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    if not lines:
        return entries
    buffer: List[str] = []
    for line in lines:
        if DEGREE_RE.search(line) and buffer:
            entries.append(_parse_edu_block(buffer))
            buffer = [line]
        else:
            buffer.append(line)
    if buffer:
        entries.append(_parse_edu_block(buffer))
    return [e for e in entries if e.get("degree") or e.get("institution")]


def _parse_edu_block(lines: List[str]) -> Dict[str, Any]:
    joined = " | ".join(lines)
    degree_match = DEGREE_RE.search(joined)
    years = YEAR_RE.findall(joined)
    institution = None
    for ln in lines:
        if any(k in ln.lower() for k in ("university", "institute", "college", "school", "academy")):
            institution = ln
            break
    if not institution and len(lines) > 1:
        institution = lines[1]
    return {
        "degree": degree_match.group(0) if degree_match else lines[0][:120],
        "institution": institution,
        "graduation_year": years[-1] if years else None,
        "raw": joined[:300],
    }


def _extract_experience(lines: List[str]) -> List[Dict[str, Any]]:
    if not lines:
        return []
    entries: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    date_range_re = re.compile(
        r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4})\s*[-–to]+\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4}|Present|Current)\b",
        re.I,
    )
    for line in lines:
        is_bullet = line.startswith("-") or line.startswith("*")
        has_date = bool(date_range_re.search(line))
        if has_date or (not is_bullet and len(line) < 95 and current and len(current["responsibilities"]) > 0):
            if current:
                entries.append(current)
            duration = date_range_re.search(line)
            title_part = date_range_re.sub("", line).strip(" |-–,")
            company = None
            role = title_part
            if "|" in title_part:
                pieces = [p.strip() for p in title_part.split("|", 1)]
                role, company = pieces[0], pieces[1]
            elif " at " in title_part.lower():
                pieces = re.split(r"\s+at\s+", title_part, maxsplit=1, flags=re.I)
                role, company = pieces[0].strip(), pieces[1].strip()
            current = {
                "job_title": role or None,
                "company": company,
                "duration": duration.group(0) if duration else None,
                "responsibilities": [],
            }
        else:
            if current is None:
                current = {
                    "job_title": line if len(line) < 90 else None,
                    "company": None,
                    "duration": None,
                    "responsibilities": [],
                }
            else:
                current["responsibilities"].append(line.lstrip("-* ").strip())
    if current:
        entries.append(current)
    return entries


def _extract_projects(lines: List[str], taxonomy_skills: Sequence[Any]) -> List[Dict[str, Any]]:
    if not lines:
        return []
    projects: List[Dict[str, Any]] = []
    current_title: Optional[str] = None
    desc_lines: List[str] = []

    def flush():
        if not current_title and not desc_lines:
            return
        desc = " ".join(desc_lines).strip()
        tech = [s["skill_name"] for s in extract_canonical_skills(f"{current_title or ''} {desc}", taxonomy_skills)]
        achievements = [ln for ln in desc_lines if re.search(r"\b\d+%|\b\d+x|\breduced\b|\bincreased\b|\bimproved\b", ln, re.I)]
        projects.append(
            {
                "title": current_title or "Untitled Project",
                "description": desc,
                "technologies": tech,
                "achievements": achievements,
            }
        )

    for line in lines:
        is_bullet = line.startswith("-") or line.startswith("*")
        if not is_bullet and len(line) <= 85 and (current_title is None or desc_lines):
            if current_title:
                flush()
                desc_lines = []
            current_title = line.strip(" |-:")
        else:
            desc_lines.append(line.lstrip("-* ").strip())
    flush()
    return projects


def _extract_certifications(lines: List[str]) -> List[Dict[str, Any]]:
    certs: List[Dict[str, Any]] = []
    for line in lines:
        clean = line.lstrip("-* ").strip()
        if not clean:
            continue
        issuer = None
        name = clean
        if " - " in clean:
            name, issuer = [p.strip() for p in clean.split(" - ", 1)]
        elif "|" in clean:
            name, issuer = [p.strip() for p in clean.split("|", 1)]
        certs.append({"name": name, "issuer": issuer})
    return certs


def _try_llm_extract(text: str) -> Optional[Dict[str, Any]]:
    if not settings.LLM_API_KEY:
        return None
    prompt = (
        "Extract resume fields strictly from the provided text without fabricating any information. "
        "Return valid JSON with keys: personal_info (full_name, email, phone, location), "
        "summary (string or null), education (list), experience (list), projects (list), "
        "certifications (list). Resume text:\n\n" + text[:12000]
    )
    try:
        with httpx.Client(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
            resp = client.post(
                f"{settings.LLM_API_BASE_URL.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"},
                json={
                    "model": settings.LLM_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.0,
                },
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            if isinstance(parsed, dict):
                return parsed
    except Exception as exc:
        logger.warning("LLM extraction unavailable or timed out (%s). Falling back to deterministic parser.", type(exc).__name__)
    return None


def build_structured_profile(
    text: str,
    taxonomy_skills: Sequence[Any],
    ocr_required: bool = False,
    layout_mode: str = "single_column",
) -> tuple[Dict[str, Any], str]:
    if ocr_required or not text.strip():
        return (
            {
                "personal_info": {
                    "full_name": None,
                    "email": None,
                    "phone": None,
                    "location": None,
                    "needs_verification": ["full_name", "email", "phone"],
                },
                "summary": None,
                "skills": [],
                "skills_by_category": {},
                "education": [],
                "experience": [],
                "projects": [],
                "certifications": [],
                "ocr_required": ocr_required,
                "layout_mode": layout_mode,
                "pii_audit": {"emails_redacted": 0, "phones_redacted": 0, "urls_redacted": 0, "names_redacted": 0},
                "notes": ["No selectable text extracted. OCR processing is required before skill analysis."],
            },
            "none_ocr_required",
        )

    canonical_skills = extract_canonical_skills(text, taxonomy_skills)
    skills_by_category: Dict[str, List[str]] = {}
    for sk in canonical_skills:
        skills_by_category.setdefault(sk["category"], []).append(sk["skill_name"])

    llm_data = _try_llm_extract(text)
    if llm_data is not None:
        personal = llm_data.get("personal_info") or {}
        needs_v = [k for k in ("full_name", "email", "phone") if not personal.get(k)]
        personal["needs_verification"] = needs_v
        redacted_preview, pii_stats = redact_pii_text(text, personal.get("full_name"))
        return (
            {
                "personal_info": personal,
                "summary": llm_data.get("summary"),
                "skills": canonical_skills,
                "skills_by_category": skills_by_category,
                "education": llm_data.get("education") or [],
                "experience": llm_data.get("experience") or [],
                "projects": llm_data.get("projects") or [],
                "certifications": llm_data.get("certifications") or [],
                "ocr_required": False,
                "layout_mode": layout_mode,
                "pii_audit": {**pii_stats, "redacted_preview": redacted_preview[:600]},
                "notes": [],
            },
            f"llm:{settings.LLM_MODEL}",
        )

    sections = split_sections(text)
    personal = _extract_personal_info(text, sections.get("header", []))
    summary = " ".join(sections.get("summary", [])).strip() or None
    education = _extract_education(sections.get("education", []))
    experience = _extract_experience(sections.get("experience", []))
    projects = _extract_projects(sections.get("projects", []), taxonomy_skills)
    certifications = _extract_certifications(sections.get("certifications", []))
    redacted_preview, pii_stats = redact_pii_text(text, personal.get("full_name"))

    notes: List[str] = []
    if personal["needs_verification"]:
        notes.append(f"Verify extracted contact fields: {', '.join(personal['needs_verification'])}.")
    notes.append(
        "Parsed using deterministic spatial NLP rules (no external LLM_API_KEY configured). Please review and edit any uncertain fields."
    )

    return (
        {
            "personal_info": personal,
            "summary": summary,
            "skills": canonical_skills,
            "skills_by_category": skills_by_category,
            "education": education,
            "experience": experience,
            "projects": projects,
            "certifications": certifications,
            "ocr_required": False,
            "layout_mode": layout_mode,
            "pii_audit": {**pii_stats, "redacted_preview": redacted_preview[:600]},
            "notes": notes,
        },
        "deterministic_nlp",
    )
