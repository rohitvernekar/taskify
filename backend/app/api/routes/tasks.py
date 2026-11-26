"""Task endpoints — read and write."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskDetailResponse, TaskResponse, TaskUpdate
from app.services.task import TaskService

router = APIRouter(prefix="/api/v1", tags=["tasks"])


@router.get("/projects/{project_id}/tasks", response_model=list[TaskResponse])
def list_tasks(project_id: int, db: Session = Depends(get_db)) -> list[Task]:
    """Return all tasks for a project ordered by created_at ascending.

    Returns HTTP 404 if the project does not exist.
    Returns an empty list if the project has no tasks.
    No authentication required.
    """
    return TaskService.get_by_project_id_or_404(db, project_id)


@router.get("/tasks/{task_id}", response_model=TaskDetailResponse)
def get_task(task_id: int, db: Session = Depends(get_db)) -> Task:
    """Return full task detail including all comments in ascending order.

    Returns HTTP 404 if the task does not exist.
    No authentication required.
    Comments are ordered by created_at ascending via the Task.comments ORM relationship.
    Comments list is populated from the Task.comments ORM relationship
    (empty list when no comments exist).
    """
    return TaskService.get_by_id_or_404(db, task_id)


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    project_id: int,
    body: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    """Create a new task in the To Do column.

    New tasks always start with column='todo'.
    Requires X-User-Id header.
    Returns HTTP 201 with the created task.
    Returns HTTP 401 if X-User-Id is missing or invalid.
    Returns HTTP 404 if the project does not exist.
    Returns HTTP 422 if the request body fails validation.
    """
    return TaskService.create_task(db, body, project_id, current_user.id)


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    body: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    """Partially update a task (title, description, column, or assignee).

    At least one field must be provided in the request body.
    All column transitions are permitted (no direction restrictions, FR-006).
    Requires X-User-Id header.
    Returns HTTP 200 with the updated task (without comments — use GET for full detail).
    Returns HTTP 401 if X-User-Id is missing or invalid.
    Returns HTTP 404 if the task does not exist.
    Returns HTTP 422 if no field is provided or a field fails validation.
    """
    return TaskService.update_task(db, task_id, body)
