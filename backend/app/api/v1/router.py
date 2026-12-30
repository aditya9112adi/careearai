"""API v1 router aggregator."""
from fastapi import APIRouter

from app.api.v1 import admin, auth, bookmarks, careers, dashboard, learning, resumes, skills

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(resumes.router)
api_router.include_router(skills.router)
api_router.include_router(careers.router)
api_router.include_router(learning.router)
api_router.include_router(bookmarks.router)
api_router.include_router(admin.router)
