"""Pydantic v2 schemas for the Project entity."""
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.user import UserResponse


class ProjectCreate(BaseModel):
    """Payload for POST /api/v1/projects."""

    name: Annotated[str, Field(min_length=1, max_length=100)]
    description: Annotated[str | None, Field(max_length=2000)] = None

    @field_validator("name", mode="before")
    @classmethod
    def strip_and_require_name(cls, v: object) -> str:
        """Strip whitespace; reject whitespace-only names."""
        if not isinstance(v, str):
            raise ValueError("name must be a string")
        stripped = v.strip()
        if not stripped:
            raise ValueError("Project name must not be empty or whitespace-only")
        return stripped


class ProjectResponse(BaseModel):
    """Project representation returned by list and detail endpoints."""

    id: int
    name: str
    description: str | None
    creator: UserResponse
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
