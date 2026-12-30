"""Comparative baseline rankers (Exact Keyword Overlap, TF-IDF Cosine, Okapi BM25) & PII Invariance Audit."""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Dict, List, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.ai_engine.embeddings.vector_store import build_candidate_text, build_role_text, role_vector_index

TOKEN_RE = re.compile(r"[A-Za-z0-9\+\#\.]{2,}")


def _tokenize(text: str) -> List[str]:
    return [t.lower() for t in TOKEN_RE.findall(text or "")]


def compute_keyword_overlap_score(candidate_skills: set[str], role: Any) -> float:
    role_skills = {
        rs.skill.skill_name.lower()
        for rs in (getattr(role, "role_skills", []) or [])
        if getattr(rs, "skill", None)
    }
    if not role_skills:
        return 0.0
    cand_lower = {s.lower() for s in candidate_skills}
    inter = len(cand_lower & role_skills)
    return round(inter / len(role_skills), 4)


def compute_bm25_scores(query_text: str, role_texts: List[str], k1: float = 1.5, b: float = 0.75) -> List[float]:
    """Compute Okapi BM25 scores per role document (Equation 6.3)."""
    if not role_texts:
        return []
    docs = [_tokenize(rt) for rt in role_texts]
    n_docs = len(docs)
    avgdl = sum(len(d) for d in docs) / max(n_docs, 1)

    df: Counter[str] = Counter()
    for d in docs:
        for term in set(d):
            df[term] += 1

    q_tokens = set(_tokenize(query_text))
    raw_scores: List[float] = []
    for doc in docs:
        tf = Counter(doc)
        doc_len = len(doc) or 1
        score = 0.0
        for term in q_tokens:
            if term not in tf:
                continue
            n_q = df.get(term, 0)
            idf = math.log((n_docs - n_q + 0.5) / (n_q + 0.5) + 1.0)
            freq = tf[term]
            denom = freq + k1 * (1.0 - b + b * (doc_len / max(avgdl, 1.0)))
            score += idf * ((freq * (k1 + 1.0)) / max(denom, 1e-9))
        raw_scores.append(score)

    max_s = max(raw_scores) if raw_scores else 0.0
    if max_s <= 0:
        return [0.0 for _ in raw_scores]
    return [round(s / max_s, 4) for s in raw_scores]


def compute_tfidf_scores(query_text: str, role_texts: List[str]) -> List[float]:
    if not role_texts or not query_text.strip():
        return [0.0 for _ in role_texts]
    vec = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        token_pattern=r"(?u)\b[A-Za-z0-9\+\#\.][A-Za-z0-9\+\#\.\-]*\b",
        stop_words="english",
    )
    mat = vec.fit_transform(role_texts + [query_text])
    sims = cosine_similarity(mat[-1], mat[:-1])[0]
    return [round(float(max(0.0, min(1.0, s))), 4) for s in sims]


def benchmark_all_paradigms(profile: Dict[str, Any], roles: Sequence[Any]) -> Dict[str, Any]:
    """Compare Primary Semantic Matcher against Keyword Overlap, TF-IDF Cosine, and Okapi BM25."""
    candidate_text = build_candidate_text(profile)
    candidate_skills = {
        str(s.get("skill_name"))
        for s in (profile.get("skills") or [])
        if isinstance(s, dict) and s.get("skill_name")
    }
    role_texts = [build_role_text(r) for r in roles]

    bm25_norm = compute_bm25_scores(candidate_text, role_texts)
    tfidf_scores = compute_tfidf_scores(candidate_text, role_texts)
    semantic_hits = {h.role_id: h.cosine_score for h in role_vector_index.search(candidate_text, top_k=len(roles))}

    rows: List[Dict[str, Any]] = []
    for idx, role in enumerate(roles):
        kw = compute_keyword_overlap_score(candidate_skills, role)
        tf = tfidf_scores[idx] if idx < len(tfidf_scores) else 0.0
        bm = bm25_norm[idx] if idx < len(bm25_norm) else 0.0
        sem = round(float(semantic_hits.get(role.role_id, 0.0)), 4)
        rows.append(
            {
                "role_id": role.role_id,
                "role_title": role.role_title,
                "domain": role.domain,
                "semantic_score": round(sem * 100, 1),
                "keyword_overlap": round(kw * 100, 1),
                "tfidf_cosine": round(tf * 100, 1),
                "bm25_normalized": round(bm * 100, 1),
            }
        )
    rows.sort(key=lambda r: r["semantic_score"], reverse=True)

    return {
        "rows": rows,
        "summary": {
            "avg_semantic": round(float(np.mean([r["semantic_score"] for r in rows])) if rows else 0.0, 1),
            "avg_keyword": round(float(np.mean([r["keyword_overlap"] for r in rows])) if rows else 0.0, 1),
            "avg_tfidf": round(float(np.mean([r["tfidf_cosine"] for r in rows])) if rows else 0.0, 1),
            "avg_bm25": round(float(np.mean([r["bm25_normalized"] for r in rows])) if rows else 0.0, 1),
        },
    }


def run_pii_invariance_check(profile: Dict[str, Any], roles: Sequence[Any]) -> Dict[str, Any]:
    """Counterfactual TC-09 test: mutate synthetic PII (name, email, phone, location) and verify zero score drift."""
    base_text = build_candidate_text(profile)
    base_hits = {h.role_id: h.cosine_score for h in role_vector_index.search(base_text, top_k=len(roles))}

    mutated_profile = dict(profile)
    mutated_profile["personal_info"] = {
        "full_name": "Counterfactual Synthetic Candidate",
        "email": "counterfactual.audit@example.org",
        "phone": "+1-555-019-9999",
        "location": "Zurich, Switzerland",
    }
    mutated_text = build_candidate_text(mutated_profile)
    mutated_hits = {h.role_id: h.cosine_score for h in role_vector_index.search(mutated_text, top_k=len(roles))}

    max_drift = 0.0
    for rid, base_s in base_hits.items():
        diff = abs(base_s - mutated_hits.get(rid, 0.0))
        if diff > max_drift:
            max_drift = diff

    return {
        "passed": max_drift < 1e-6,
        "max_score_drift": round(max_drift, 8),
        "roles_checked": len(base_hits),
        "verdict": (
            "Zero demographic/PII drift verified: PII attributes are stripped prior to vectorization."
            if max_drift < 1e-6
            else "Non-zero drift detected."
        ),
    }
