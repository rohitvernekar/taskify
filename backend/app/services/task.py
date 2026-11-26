"""Business logic layer for the Task domain."""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.task import Task
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository
from app.repositories.user import UserRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    """Service for task-related operations."""

    @staticmethod
    def get_by_project_id_or_404(db: Session, project_id: int) -> list[Task]:
        """Return tasks for a project.

        Raises HTTP 404 if the project does not exist.
        Returns an empty list if the project exists but has no tasks.
        """
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")
        return TaskRepository.get_by_project_id(db, project_id)

    @staticmethod
    def get_by_id_or_404(db: Session, task_id: int) -> Task:
        """Return a task with comments.

        Raises HTTP 404 if not found.
        """
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @staticmethod
    def create_task(
        db: Session, data: TaskCreate, project_id: int, creator_id: int
    ) -> Task:
        """Create a new task in the todo column.

        Raises HTTP 404 if the project does not exist.
        Raises HTTP 422 (via Pydantic) if assignee_id is outside 1–5.
        """
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")
        # Confirm the assignee exists in the seeded set.
        assignee = UserRepository.get_by_id(db, data.assignee_id)
        if assignee is None:
            raise HTTPException(
                status_code=422,
                detail=[{"loc": ["body", "assignee_id"], "msg": "Assignee not found", "type": "value_error"}],
            )
        return TaskRepository.create(db, data, project_id, creator_id)

    @staticmethod
    def update_task(db: Session, task_id: int, data: TaskUpdate) -> Task:
        """Apply partial update to a task.

        Raises HTTP 404 if the task does not exist.
        """
        task = TaskRepository.get_by_id(db, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return TaskRepository.update(db, task, data)
