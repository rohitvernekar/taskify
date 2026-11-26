"""Pydantic v2 schemas for the Task entity."""
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.comment import CommentResponse
from app.schemas.common import KanbanColumn
from app.schemas.user import UserResponse


class TaskCreate(BaseModel):
    """Payload for POST /api/v1/projects/{project_id}/tasks."""

    title: Annotated[str, Field(min_length=1, max_length=100)]
    description: Annotated[str | None, Field(max_length=2000)] = None
    assignee_id: Annotated[int, Field(ge=1, le=5)]

    @field_validator("title", mode="before")
    @classmethod
    def strip_and_require_title(cls, v: object) -> str:
        """Strip whitespace; reject whitespace-only titles."""
        if not isinstance(v, str):
            raise ValueError("title must be a string")
        stripped = v.strip()
        if not stripped:
            raise ValueError("Task title must not be empty or whitespace-only")
        return stripped


class TaskUpdate(BaseModel):
    """Payload for PATCH /api/v1/tasks/{task_id}. At least one field required."""

    title: Annotated[str | None, Field(max_length=100)] = None
    description: Annotated[str | None, Field(max_length=2000)] = None
    column: KanbanColumn | None = None
    assignee_id: Annotated[int | None, Field(ge=1, le=5)] = None

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: object) -> object:
        """Strip whitespace from title if provided."""
        if isinstance(v, str):
            stripped = v.strip()
            if not stripped:
                raise ValueError("Task title must not be empty or whitespace-only")
            return stripped
        return v

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "TaskUpdate":
        """Reject empty-body PATCH requests (all four fields None)."""
        if all(
            f is None
            for f in (self.title, self.description, self.column, self.assignee_id)
        ):
            raise ValueError(
                "At least one field (title, description, column, assignee_id) must be provided"
            )
        return self


class TaskResponse(BaseModel):
    """Task representation for list endpoints and PATCH responses."""

    id: int
    project_id: int
    title: str
    description: str | None
    column: KanbanColumn
    assignee: UserResponse
    creator: UserResponse
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskDetailResponse(TaskResponse):
    """Task with full comment list — returned by GET /api/v1/tasks/{task_id}."""

    comments: list[CommentResponse] = []
