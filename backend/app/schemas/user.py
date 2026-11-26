"""Pydantic v2 response schema for the User entity."""
from pydantic import BaseModel, ConfigDict


class UserResponse(BaseModel):
    """Public user representation returned by all endpoints that embed a user."""

    id: int
    name: str
    role: str

    model_config = ConfigDict(from_attributes=True)
