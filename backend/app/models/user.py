"""SQLAlchemy ORM model for the User entity."""
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.comment import Comment
    from app.models.project import Project
    from app.models.task import Task


class User(Base):
    """Predefined team member. Seeded at startup; not creatable via API."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(
        Enum("product_manager", "engineer", name="user_role"),
        nullable=False,
    )

    created_projects: Mapped[list[Project]] = relationship(
        "Project", back_populates="creator"
    )
    assigned_tasks: Mapped[list[Task]] = relationship(
        "Task", foreign_keys="Task.assignee_id", back_populates="assignee"
    )
    created_tasks: Mapped[list[Task]] = relationship(
        "Task", foreign_keys="Task.creator_id", back_populates="creator"
    )
    comments: Mapped[list[Comment]] = relationship("Comment", back_populates="author")
