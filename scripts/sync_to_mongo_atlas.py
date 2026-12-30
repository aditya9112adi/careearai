"""Sync all CareerPath AI collections into MongoDB Atlas."""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.database.mongo_mirror import sync_all_to_mongo  # noqa: E402
from app.database.session import SessionLocal  # noqa: E402


def main() -> None:
    db = SessionLocal()
    try:
        counts = sync_all_to_mongo(db)
        print("Synced collections to MongoDB Atlas successfully:")
        for coll, cnt in counts.items():
            print(f"  - {coll}: {cnt} documents")
    finally:
        db.close()


if __name__ == "__main__":
    main()
