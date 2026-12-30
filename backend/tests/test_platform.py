"""End-to-end pytest suite for CareerPath AI backend & AI/ML pipeline."""
from __future__ import annotations

import io
import sys
import uuid
from pathlib import Path

import pytest
from docx import Document
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(PROJECT_ROOT))

from app.ai_engine.skill_extraction.normalizer import extract_canonical_skills  # noqa: E402
from app.ai_engine.skill_gap.analyzer import analyze_skill_gap  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.database.session import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models.job_role import JobRole  # noqa: E402
from app.models.skill import Skill  # noqa: E402
from scripts.seed_database import seed  # noqa: E402


def _make_pdf_bytes(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 780
    for line in lines:
        c.drawString(50, y, line)
        y -= 18
    c.save()
    return buf.getvalue()


def _make_blank_pdf_bytes() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.rect(50, 50, 100, 100, fill=1)  # no selectable text (simulates scanned PDF)
    c.save()
    return buf.getvalue()


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    doc = Document()
    for p in paragraphs:
        doc.add_paragraph(p)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture(scope="module")
def client():
    seed()
    with TestClient(app) as tc:
        yield tc


@pytest.fixture(scope="module")
def candidate_a(client: TestClient):
    email = f"cand_a_{uuid.uuid4().hex[:8]}@example.com"
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ananya Verma",
            "email": email,
            "password": "StrongPassword123",
            "headline": "ML & Backend Engineer",
            "location": "Hyderabad, IN",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {"email": email, "token": data["access_token"], "headers": {"Authorization": f"Bearer {data['access_token']}"}}


@pytest.fixture(scope="module")
def candidate_b(client: TestClient):
    email = f"cand_b_{uuid.uuid4().hex[:8]}@example.com"
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Rohan Nair",
            "email": email,
            "password": "StrongPassword123",
        },
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"email": email, "token": token, "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture(scope="module")
def admin_headers(client: TestClient):
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": settings.ADMIN_EMAIL, "password": settings.ADMIN_PASSWORD},
    )
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_health_check(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_auth_duplicate_and_invalid_login(client: TestClient, candidate_a):
    dup = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Dup", "email": candidate_a["email"], "password": "StrongPassword123"},
    )
    assert dup.status_code == 409

    bad = client.post(
        "/api/v1/auth/login",
        json={"email": candidate_a["email"], "password": "wrong-password"},
    )
    assert bad.status_code == 401

    me = client.get("/api/v1/auth/me", headers=candidate_a["headers"])
    assert me.status_code == 200
    assert me.json()["email"] == candidate_a["email"]


def test_alias_normalization_and_tech_tokens(client: TestClient):
    db = SessionLocal()
    try:
        skills = db.query(Skill).all()
        sample = "We go to meetings and built services with sklearn, tf2, pg, C++, C#, .NET, and Node.js."
        detected = {s["skill_name"] for s in extract_canonical_skills(sample, skills)}
        assert "scikit-learn" in detected
        assert "TensorFlow" in detected
        assert "PostgreSQL" in detected
        assert "C++" in detected
        assert "C#" in detected
        assert ".NET" in detected
        assert "Node.js" in detected
        assert "Go" not in detected  # "go to" must NOT falsely trigger Go language
    finally:
        db.close()


def test_file_signature_and_extension_validation(client: TestClient, candidate_a):
    # Unsupported extension
    r1 = client.post(
        "/api/v1/resumes/upload",
        headers=candidate_a["headers"],
        files={"file": ("malware.exe", b"MZ\x90\x00", "application/octet-stream")},
    )
    assert r1.status_code == 422

    # Fake PDF signature
    r2 = client.post(
        "/api/v1/resumes/upload",
        headers=candidate_a["headers"],
        files={"file": ("fake.pdf", b"This is not really a PDF", "application/pdf")},
    )
    assert r2.status_code == 422
    assert r2.json()["error"]["code"] == "INVALID_FILE_SIGNATURE"

    # Corrupted DOCX
    r3 = client.post(
        "/api/v1/resumes/upload",
        headers=candidate_a["headers"],
        files={
            "file": (
                "bad.docx",
                b"PK\x03\x04corruptedbytes",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert r3.status_code == 422


def test_scanned_pdf_detection(client: TestClient, candidate_a):
    pdf_bytes = _make_blank_pdf_bytes()
    r = client.post(
        "/api/v1/resumes/upload",
        headers=candidate_a["headers"],
        files={"file": ("scanned.pdf", pdf_bytes, "application/pdf")},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["ocr_required"] is True
    assert body["eval_score"] == 0.0
    assert body["structured_profile"]["skills"] == []


def test_full_pdf_resume_pipeline_and_roadmap(client: TestClient, candidate_a, candidate_b):
    pdf_v1 = _make_pdf_bytes(
        [
            "Ananya Verma",
            "ananya.verma@example.com | +91 9876543210 | Hyderabad, India",
            "Summary",
            "Machine learning enthusiast experienced in Python, SQL, and predictive modeling.",
            "Technical Skills",
            "Python, SQL, sklearn, Pandas, NumPy, pg, Git",
            "Projects",
            "Fraud Detection Pipeline",
            "Built ML classifier using sklearn and Pandas reducing false positives by 22%.",
            "Education",
            "B.Tech Computer Science, National Institute of Technology, 2024",
        ]
    )
    up1 = client.post(
        "/api/v1/resumes/upload",
        headers=candidate_a["headers"],
        files={"file": ("ananya_v1.pdf", pdf_v1, "application/pdf")},
    )
    assert up1.status_code == 201, up1.text
    r1 = up1.json()
    r1_id = r1["resume_id"]
    assert r1["ocr_required"] is False
    assert r1["eval_score"] > 50
    detected_names = {s["skill_name"] for s in r1["structured_profile"]["skills"]}
    assert "Python" in detected_names
    assert "scikit-learn" in detected_names
    assert "PostgreSQL" in detected_names

    # Authorization: candidate_b CANNOT access candidate_a's resume
    forbidden = client.get(f"/api/v1/resumes/{r1_id}", headers=candidate_b["headers"])
    assert forbidden.status_code == 403

    # Evaluation endpoint
    ev = client.get(f"/api/v1/resumes/{r1_id}/eval", headers=candidate_a["headers"])
    assert ev.status_code == 200
    assert "section_scores" in ev.json()["evaluation"]

    # Recommendations
    recs_resp = client.post(
        "/api/v1/careers/recommend",
        headers=candidate_a["headers"],
        json={"resume_id": r1_id, "top_k": 5},
    )
    assert recs_resp.status_code == 200, recs_resp.text
    recs = recs_resp.json()
    assert len(recs) == 5
    top_rec = recs[0]
    assert top_rec["score_label"] == "Semantic Match Score"
    assert "matrix" in top_rec["gap_summary"]
    assert "feature_contributions" in top_rec["xai_reasons"]
    assert "shap_attributions" in top_rec["xai_reasons"]
    assert "lime_surrogate" in top_rec["xai_reasons"]
    assert "baseline_scores" in top_rec["xai_reasons"]

    # Benchmark & Counterfactual PII Invariance endpoint (TC-09)
    bench = client.get(f"/api/v1/careers/benchmark/{r1_id}", headers=candidate_a["headers"])
    assert bench.status_code == 200, bench.text
    b_data = bench.json()
    assert len(b_data["rows"]) >= 15
    assert "bm25_normalized" in b_data["rows"][0]
    assert b_data["pii_invariance_check"]["passed"] is True
    assert b_data["pii_invariance_check"]["max_score_drift"] == 0.0

    # Learning roadmap
    rm = client.get(f"/api/v1/learning/roadmap/{top_rec['rec_id']}", headers=candidate_a["headers"])
    assert rm.status_code == 200
    assert "steps" in rm.json()

    # Advisory PDF report download
    rep = client.get(f"/api/v1/resumes/{r1_id}/report", headers=candidate_a["headers"])
    assert rep.status_code == 200
    assert rep.headers["content-type"] == "application/pdf"
    assert rep.content.startswith(b"%PDF-")

    # Upload DOCX v2 with additional skills -> compare versions
    docx_v2 = _make_docx_bytes(
        [
            "Ananya Verma",
            "ananya.verma@example.com | +91 9876543210 | Hyderabad, India",
            "Summary",
            "ML Engineer skilled in Python, Machine Learning, Docker, FastAPI, and tf2.",
            "Skills",
            "Python, SQL, sklearn, tf2, PyTorch, Docker, FastAPI, MLOps, pg, Git, REST APIs",
            "Experience",
            "ML Engineer Intern | Acme Analytics | Jan 2025 - Jun 2025",
            "- Deployed FastAPI inference services in Docker improving latency by 35%.",
        ]
    )
    up2 = client.post(
        "/api/v1/resumes/upload",
        headers=candidate_a["headers"],
        files={
            "file": (
                "ananya_v2.docx",
                docx_v2,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert up2.status_code == 201, up2.text
    r2_id = up2.json()["resume_id"]

    cmp_resp = client.get(f"/api/v1/resumes/compare/{r1_id}/{r2_id}", headers=candidate_a["headers"])
    assert cmp_resp.status_code == 200
    cmp_data = cmp_resp.json()
    assert "Docker" in cmp_data["newly_acquired_skills"]
    assert "FastAPI" in cmp_data["newly_acquired_skills"]


def test_skill_gap_classification_rules():
    db = SessionLocal()
    try:
        java_role = db.query(JobRole).filter(JobRole.role_title == "Java Developer").first()
        assert java_role is not None
        gap = analyze_skill_gap({"Java", "SQL", "REST APIs"}, java_role.role_skills)
        assert "Java" in gap["matched"]
        assert "Spring Boot" in gap["partially_matched"]  # related to Java + REST APIs
        assert "Docker" in gap["missing"]
    finally:
        db.close()


def test_admin_rbac_and_analytics(client: TestClient, candidate_a, admin_headers):
    # Candidate denied admin access
    denied = client.get("/api/v1/admin/analytics", headers=candidate_a["headers"])
    assert denied.status_code == 403

    # Admin analytics
    analytics = client.get("/api/v1/admin/analytics", headers=admin_headers)
    assert analytics.status_code == 200
    counts = analytics.json()["counts"]
    assert counts["total_roles"] >= 15
    assert counts["total_skills"] >= 60

    # Admin rebuild vector index
    rebuild = client.post("/api/v1/admin/index/rebuild", headers=admin_headers)
    assert rebuild.status_code == 200
    assert rebuild.json()["status"] == "rebuilt"
