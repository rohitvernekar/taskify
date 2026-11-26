"""Database access layer for the Comment entity."""
from sqlalchemy.orm import Session, joinedload

from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


class CommentRepository:
    """Repository for comment CRUD operations."""

    @staticmethod
    def get_by_task_id(db: Session, task_id: int) -> list[Comment]:
        """Return all comments for a task ordered by created_at ascending."""
        return (
            db.query(Comment)
            .options(joinedload(Comment.author))
            .filter(Comment.task_id == task_id)
            .order_by(Comment.created_at.asc())
            .all()
        )

    @staticmethod
    def get_by_id(db: Session, comment_id: int) -> Comment | None:
        """Return the comment with joined author, or None."""
        return (
            db.query(Comment)
            .options(joinedload(Comment.author))
            .filter(Comment.id == comment_id)
            .first()
        )

    @staticmethod
    def create(
        db: Session,
        data: CommentCreate,
        task_id: int,
        author_id: int,
    ) -> Comment:
        """Insert a new comment and return the hydrated instance."""
        comment = Comment(
            task_id=task_id,
            body=data.body,
            author_id=author_id,
            is_edited=False,
        )
        db.add(comment)
        db.flush()
        db.refresh(comment)
        return CommentRepository.get_by_id(db, comment.id)  # type: ignore[return-value]

    @staticmethod
    def update_body(db: Session, comment: Comment, data: CommentUpdate) -> Comment:
        """Update comment body and set is_edited=True."""
        comment.body = data.body
        comment.is_edited = True
        db.flush()
        db.refresh(comment)
        return comment

    @staticmethod
    def delete(db: Session, comment: Comment) -> None:
        """Hard-delete comment. No soft-delete."""
        db.delete(comment)
        db.flush()
