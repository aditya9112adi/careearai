"""FastAPI dependencies for authentication, authorization, and database sessions."""
from __future__ import annotations

import uuid
from typing import Optional

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials or not credentials.credentials:
        raise UnauthorizedError("Missing bearer authentication token.")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id_str = payload.get("sub")
        if not user_id_str:
            raise UnauthorizedError("Token payload missing subject claim.")
        user_id = uuid.UUID(user_id_str)
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError(
            "Authentication token has expired.",
            remediation="Sign in again to obtain a fresh access token.",
        ) from exc
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise UnauthorizedError("Invalid authentication token.") from exc

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user or not user.is_active:
        raise UnauthorizedError("User account is inactive or no longer exists.")
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise ForbiddenError(
            "Administrator privileges are required.",
            remediation="Sign in with an administrator account to access this endpoint.",
        )
    return current_user
