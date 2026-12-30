"""MongoDB Atlas connection manager and index setup."""
from __future__ import annotations

import logging
from typing import Optional

import certifi
from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from app.core.config import settings

logger = logging.getLogger(__name__)

_mongo_client: Optional[MongoClient] = None


def is_mongo_enabled() -> bool:
    return bool(settings.MONGODB_URI and settings.DATABASE_PROVIDER.lower() == "mongodb")


def get_mongo_client() -> Optional[MongoClient]:
    global _mongo_client
    if not is_mongo_enabled():
        return None
    if _mongo_client is None:
        _mongo_client = MongoClient(
            settings.MONGODB_URI,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=8000,
            connectTimeoutMS=8000,
        )
    return _mongo_client


def get_mongo_db() -> Optional[Database]:
    client = get_mongo_client()
    if client is None:
        return None
    return client[settings.MONGODB_DB_NAME]


def ping_mongo() -> bool:
    client = get_mongo_client()
    if client is None:
        return False
    try:
        res = client.admin.command("ping")
        return bool(res.get("ok") == 1)
    except Exception as exc:
        logger.warning("MongoDB Atlas ping failed: %s", type(exc).__name__)
        return False


def ensure_mongo_indexes(db: Database) -> None:
    db.users.create_index([("user_id", ASCENDING)], unique=True)
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.skills.create_index([("skill_id", ASCENDING)], unique=True)
    db.skills.create_index([("skill_name", ASCENDING)], unique=True)
    db.job_roles.create_index([("role_id", ASCENDING)], unique=True)
    db.job_roles.create_index([("role_title", ASCENDING)], unique=True)
    db.learning_resources.create_index([("res_id", ASCENDING)], unique=True)
    db.learning_resources.create_index([("skill_id", ASCENDING)])
    db.resumes.create_index([("resume_id", ASCENDING)], unique=True)
    db.resumes.create_index([("user_id", ASCENDING)])
    db.recommendations.create_index([("rec_id", ASCENDING)], unique=True)
    db.recommendations.create_index([("resume_id", ASCENDING)])
    db.bookmarks.create_index(
        [("user_id", ASCENDING), ("item_type", ASCENDING), ("item_id", ASCENDING)],
        unique=True,
    )
    db.user_progress.create_index([("user_id", ASCENDING)])
    db.audit_logs.create_index([("event_type", ASCENDING)])
