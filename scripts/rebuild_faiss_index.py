"""CLI helper to rebuild the FAISS/vector index from PostgreSQL/SQLite job roles."""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy.orm import joinedload  # noqa: E402

from app.ai_engine.embeddings.vector_store import role_vector_index  # noqa: E402
from app.database.session import SessionLocal  # noqa: E402
from app.models.job_role import JobRole, RoleSkill  # noqa: E402


def main() -> None:
    db = SessionLocal()
    try:
        roles = (
            db.query(JobRole)
            .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
            .order_by(JobRole.role_id)
            .all()
        )
        meta = role_vector_index.rebuild(roles)
        for role in roles:
            role.faiss_vector_id = role.role_id
        db.commit()
        print("Vector index rebuilt successfully:", meta)
    finally:
        db.close()


if __name__ == "__main__":
    main()
