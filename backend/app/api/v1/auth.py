"""Authentication and user profile endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import (
    AuthTokenResponse,
    LoginRequest,
    RegisterRequest,
    UserProfileUpdate,
    UserResponse,
)
from app.services.audit import record_audit_event

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise ConflictError(
            "An account with this email already exists.",
            remediation="Sign in with your existing account or use a different email address.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role="candidate",
        headline=payload.headline,
        location=payload.location,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    record_audit_event(db, "USER_REGISTERED", user_id=user.user_id, details={"role": user.role})
    token = create_access_token(subject=str(user.user_id), role=user.role)
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError(
            "Invalid email or password.",
            remediation="Double-check your credentials and try again.",
        )
    if not user.is_active:
        raise UnauthorizedError("Your account has been deactivated by an administrator.")

    token = create_access_token(subject=str(user.user_id), role=user.role)
    record_audit_event(db, "USER_LOGIN", user_id=user.user_id)
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.put("/me", response_model=UserResponse)
def update_me(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field in ("full_name", "headline", "location", "bio"):
        val = getattr(payload, field)
        if val is not None:
            setattr(current_user, field, val.strip() if isinstance(val, str) else val)
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)
