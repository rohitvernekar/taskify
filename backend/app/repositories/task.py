"""Database access layer for the Task entity."""
from sqlalchemy.orm import Session, joinedload

from app.models.comment import Comment
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskRepository:
    """Repository for task read and write operations."""

    @staticmethod
    def get_by_project_id(db: Session, project_id: int) -> list[Task]:
        """Return all tasks for a project ordered by created_at ascending.

        Eagerly joins assignee and creator to avoid N+1 on board render.
        """
        return (
            db.query(Task)
            .options(joinedload(Task.assignee), joinedload(Task.creator))
            .filter(Task.project_id == project_id)
            .order_by(Task.created_at.asc())
            .all()
        )

    @staticmethod
    def get_by_id(db: Session, task_id: int) -> Task | None:
        """Return a task with its assignee, creator, and comments, or None."""
        return (
            db.query(Task)
            .options(
                joinedload(Task.assignee),
                joinedload(Task.creator),
                joinedload(Task.comments).joinedload(Comment.author),
            )
            .filter(Task.id == task_id)
            .first()
        )

    @staticmethod
    def _fetch_with_relations(db: Session, task_id: int) -> Task:
        """Return the task with assignee and creator eagerly loaded."""
        result: Task = (
            db.query(Task)
            .options(joinedload(Task.assignee), joinedload(Task.creator))
            .filter(Task.id == task_id)
            .one()
        )
        return result

    @staticmethod
    def create(
        db: Session, data: TaskCreate, project_id: int, creator_id: int
    ) -> Task:
        """Insert a new task row in the todo column and return it with relations."""
        task = Task(
            project_id=project_id,
            title=data.title,
            description=data.description,
            column="todo",
            assignee_id=data.assignee_id,
            creator_id=creator_id,
        )
        db.add(task)
        db.flush()  # assigns PK without committing
        task_id = task.id
        db.commit()
        return TaskRepository._fetch_with_relations(db, task_id)

    @staticmethod
    def update(db: Session, task: Task, data: TaskUpdate) -> Task:
        """Apply explicitly-set fields from data to the task row and persist.

        Uses model_fields_set so that omitting a field leaves it unchanged, while
        sending ``description: null`` explicitly clears the description column.
        """
        provided = data.model_fields_set
        if "title" in provided and data.title is not None:
            task.title = data.title
        if "description" in provided:
            task.description = data.description  # None clears the field
        if "column" in provided and data.column is not None:
            task.column = data.column.value
        if "assignee_id" in provided and data.assignee_id is not None:
            task.assignee_id = data.assignee_id
        db.commit()
        return TaskRepository._fetch_with_relations(db, task.id)
