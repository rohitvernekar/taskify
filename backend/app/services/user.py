"""Business logic layer for the User domain."""
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user import UserRepository


class UserService:
    """Service for user-related operations."""

    @staticmethod
    def get_all(db: Session) -> list[User]:
        """Return all predefined team members."""
        return UserRepository.get_all(db)

    @staticmethod
    def get_by_id_or_401(db: Session, user_id: int) -> User:
        """Return the user with the given id.

        Raises HTTP 401 if not found (used by deps.py for X-User-Id resolution).
        """
        from fastapi import HTTPException  # noqa: PLC0415

        user = UserRepository.get_by_id(db, user_id)
        if user is None:
            raise HTTPException(status_code=401, detail="Valid X-User-Id header required")
        return user
