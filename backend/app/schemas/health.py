"""Health check response schema."""
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Backend and database health status."""

    status: str  # Always "ok" — the endpoint itself is healthy
    db: str      # "ok" or "error" depending on DB reachability
