"""Pydantic v2 schemas for the Comment entity.

Phase 2 stub: CommentResponse only.
CommentCreate and CommentUpdate are added in Phase 6 (T072).
This stub is required by TaskDetailResponse in Phase 3 (T037) to avoid
a forward-reference or circular-import error.
"""
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.user import UserResponse


class CommentResponse(BaseModel):
    """Comment representation returned by all comment endpoints."""

    id: int
    task_id: int
    body: str
    author: UserResponse
    is_edited: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommentCreate(BaseModel):
    """Request body for creating a new comment."""

    body: Annotated[str, Field(min_length=1, max_length=2000)]

    @field_validator("body", mode="before")
    @classmethod
    def strip_and_require_body(cls, v: object) -> str:
        """Strip whitespace and reject empty/whitespace-only bodies."""
        if not isinstance(v, str):
            raise ValueError("body must be a string")
        stripped = v.strip()
        if not stripped:
            raise ValueError("Comment body must not be empty or whitespace-only")
        return stripped


class CommentUpdate(BaseModel):
    """Request body for editing an existing comment."""

    body: Annotated[str, Field(min_length=1, max_length=2000)]

    @field_validator("body", mode="before")
    @classmethod
    def strip_and_require_body(cls, v: object) -> str:
        """Strip whitespace and reject empty/whitespace-only bodies."""
        if not isinstance(v, str):
            raise ValueError("body must be a string")
        stripped = v.strip()
        if not stripped:
            raise ValueError("Comment body must not be empty or whitespace-only")
        return stripped
