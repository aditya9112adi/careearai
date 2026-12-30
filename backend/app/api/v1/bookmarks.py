"""Bookmarks API for career roles and learning resources."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.job_role import JobRole
from app.models.learning_resource import LearningResource
from app.models.recommendation import Bookmark
from app.models.user import User
from app.schemas.resume import BookmarkToggleRequest

router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@router.get("")
def list_bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Bookmark)
        .filter(Bookmark.user_id == current_user.user_id)
        .order_by(Bookmark.created_at.desc())
        .all()
    )
    roles_out = []
    resources_out = []
    for bm in rows:
        if bm.item_type == "ROLE":
            role = db.query(JobRole).filter(JobRole.role_id == bm.item_id).first()
            if role:
                roles_out.append(
                    {
                        "bookmark_id": bm.id,
                        "role_id": role.role_id,
                        "role_title": role.role_title,
                        "domain": role.domain,
                        "created_at": bm.created_at,
                    }
                )
        elif bm.item_type == "RESOURCE":
            res = db.query(LearningResource).filter(LearningResource.res_id == bm.item_id).first()
            if res:
                resources_out.append(
                    {
                        "bookmark_id": bm.id,
                        "res_id": res.res_id,
                        "title": res.title,
                        "provider": res.provider,
                        "resource_url": res.resource_url,
                        "created_at": bm.created_at,
                    }
                )
    return {"roles": roles_out, "resources": resources_out}


@router.post("/toggle")
def toggle_bookmark(
    payload: BookmarkToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Bookmark)
        .filter(
            Bookmark.user_id == current_user.user_id,
            Bookmark.item_type == payload.item_type,
            Bookmark.item_id == payload.item_id,
        )
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"bookmarked": False, "item_type": payload.item_type, "item_id": payload.item_id}

    bm = Bookmark(
        user_id=current_user.user_id,
        item_type=payload.item_type,
        item_id=payload.item_id,
    )
    db.add(bm)
    db.commit()
    return {"bookmarked": True, "item_type": payload.item_type, "item_id": payload.item_id}
