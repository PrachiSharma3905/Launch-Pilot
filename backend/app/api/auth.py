"""Authentication API routes: register, login, current user, logout."""

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    MessageResponse,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
def register_user(payload: UserRegister, db: Session = Depends(get_db)) -> dict:
    """Create a new user with a bcrypt-hashed password and return a JWT."""
    email_normalized = payload.email.lower().strip()

    existing = db.query(User).filter(User.email == email_normalized).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    try:
        user = User(
            id=f"user-{uuid.uuid4().hex[:12]}",
            name=payload.name.strip(),
            email=email_normalized,
            hashed_password=hash_password(payload.password),
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Failed to register user: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user account.",
        ) from exc

    token = create_access_token(subject=user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user.to_dict(),
    }


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Sign in with email and password",
)
def login_user(payload: UserLogin, db: Session = Depends(get_db)) -> dict:
    """Authenticate a user and return a JWT access token."""
    email_normalized = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_normalized).first()

    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(subject=user.id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user.to_dict(),
    }


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the currently authenticated user",
)
def get_me(current_user: User = Depends(get_current_user)) -> dict:
    """Return the profile of the authenticated user."""
    return current_user.to_dict()


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Sign out the current user",
)
def logout_user(current_user: User = Depends(get_current_user)) -> dict:
    """
    Stateless JWT logout acknowledgement.

    Clients must discard the access token locally. The endpoint requires a valid
    token so unauthenticated callers cannot invoke it.
    """
    return {
        "status": "ok",
        "message": f"Signed out successfully. Goodbye, {current_user.name}.",
    }
