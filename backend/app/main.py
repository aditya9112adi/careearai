"""FastAPI application entry point."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging_config import configure_logging
from app.database.base import Base
from app.database.mongo import ensure_mongo_indexes, get_mongo_db, is_mongo_enabled, ping_mongo
from app.database.session import engine
from app.middleware.error_handler import CorrelationIdMiddleware, register_exception_handlers
import app.models  # noqa: F401 - register ORM models


@asynccontextmanager
async def lifespan(_app: FastAPI):
    configure_logging(settings.DEBUG)
    Base.metadata.create_all(bind=engine)
    if is_mongo_enabled():
        mdb = get_mongo_db()
        if mdb is not None:
            try:
                ensure_mongo_indexes(mdb)
            except Exception:
                pass
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-Powered Resume Analysis, Semantic Career Recommendation, Skill-Gap Analysis, "
        "Explainable AI, and Personalized Re-Education Platform."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=r"^https://careearai(-[a-z0-9-]+)?\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Correlation-ID"],
)
register_exception_handlers(app)
app.include_router(api_router)


@app.get("/health", tags=["Health"])
def health_check():
    mongo_active = is_mongo_enabled()
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database_provider": settings.DATABASE_PROVIDER,
        "mongodb_atlas_connected": ping_mongo() if mongo_active else False,
        "mongodb_db_name": settings.MONGODB_DB_NAME if mongo_active else None,
    }
