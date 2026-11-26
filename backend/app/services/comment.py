"""Business logic layer for the Comment domain."""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.repositories.comment import CommentRepository
from app.repositories.task import TaskRepository
from app.schemas.comment import CommentCreate, CommentUpdate


class CommentService:
    """Service for comment-related operations."""

    @staticmethod
    def get_by_task_or_404(db: Session, task_id: int) -> list[Comment]:
        """Return comments for a task.

        Raises HTTP 404 if the task does not exist.
        Returns empty list if task has no comments.
        """
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return CommentRepository.get_by_task_id(db, task_id)

    @staticmethod
    def create_comment(
        db: Session,
        data: CommentCreate,
        task_id: int,
        author_id: int,
    ) -> Comment:
        """Create a comment on a task.

        Raises HTTP 404 if the task does not exist.
        """
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return CommentRepository.create(db, data, task_id, author_id)

    @staticmethod
    def update_comment(
        db: Session,
        comment_id: int,
        data: CommentUpdate,
    ) -> Comment:
        """Update a comment body. Sets is_edited=True.

        Raises HTTP 404 if the comment does not exist.
        """
        comment = CommentRepository.get_by_id(db, comment_id)
        if comment is None:
            raise HTTPException(status_code=404, detail="Comment not found")
        return CommentRepository.update_body(db, comment, data)

    @staticmethod
    def delete_comment(db: Session, comment_id: int) -> None:
        """Hard-delete a comment.

        Raises HTTP 404 if the comment does not exist.
        """
        comment = CommentRepository.get_by_id(db, comment_id)
        if comment is None:
            raise HTTPException(status_code=404, detail="Comment not found")
        CommentRepository.delete(db, comment)
