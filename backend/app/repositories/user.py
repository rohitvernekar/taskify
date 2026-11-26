"""Database access layer for the User entity."""
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Read-only repository for predefined team members."""

    @staticmethod
    def get_all(db: Session) -> list[User]:
        """Return all users ordered by id ascending."""
        return db.query(User).order_by(User.id).all()

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        """Return the user with the given id, or None if not found."""
        return db.query(User).filter(User.id == user_id).first()
