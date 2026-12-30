"""Cross-dialect SQLAlchemy column types (PostgreSQL JSONB / SQLite JSON)."""
from __future__ import annotations

from sqlalchemy import JSON
from sqlalchemy.dialects.postgresql import JSONB as PG_JSONB

# Uses native PostgreSQL JSONB in production and JSON on SQLite for local dev/testing.
PortableJSON = JSON().with_variant(PG_JSONB(), "postgresql")
