"""Comment endpoints: GET/POST on task comments; PATCH/DELETE on individual comments."""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse, CommentUpdate
from app.services.comment import CommentService

router = APIRouter(prefix="/api/v1", tags=["comments"])


@router.get("/tasks/{task_id}/comments", response_model=list[CommentResponse])
def list_comments(task_id: int, db: Session = Depends(get_db)) -> list[Comment]:
    """Return all comments for a task in ascending chronological order.

    Returns HTTP 404 if the task does not exist.
    Returns empty list if the task has no comments.
    No authentication required.
    """
    return CommentService.get_by_task_or_404(db, task_id)


@router.post(
    "/tasks/{task_id}/comments",
    response_model=CommentResponse,
    status_code=201,
)
def create_comment(
    task_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Comment:
    """Add a comment to a task.

    Body must be non-empty and non-whitespace (max 2000 chars).
    Requires X-User-Id header. Returns HTTP 404 if task not found.
    """
    return CommentService.create_comment(db, data, task_id, current_user.id)


@router.patch("/comments/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    data: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Comment:
    """Edit the body of any comment. Sets is_edited=True.

    Original author attribution and created_at are preserved.
    Any user may edit any comment (FR-008a).
    Requires X-User-Id header. Returns HTTP 404 if not found.
    """
    return CommentService.update_comment(db, comment_id, data)


@router.delete("/comments/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Permanently delete a comment. No recovery mechanism.

    Any user may delete any comment (FR-008b).
    Requires X-User-Id header. Returns HTTP 404 if not found.
    """
    CommentService.delete_comment(db, comment_id)
    return Response(status_code=204)
