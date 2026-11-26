"""Shared FastAPI dependencies: database session and current user resolver."""
from typing import Generator

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    x_user_id: int | None = Header(default=None, alias="X-User-Id"),
    db: Session = Depends(get_db),
) -> User:
    """Resolve X-User-Id header to a seeded User.

    Raises HTTP 401 if the header is missing, non-integer, or references
    an ID not in the seeded set (1–5).
    """
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Valid X-User-Id header required")

    user = db.query(User).filter(User.id == x_user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Valid X-User-Id header required")

    return user
