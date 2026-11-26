"""Users read endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.services.user import UserService

router = APIRouter(prefix="/api/v1", tags=["users"])


@router.get("/users", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)) -> list[User]:
    """Return all five predefined team members.

    Used by the frontend to populate the user selector and assignee dropdowns.
    No authentication required.
    """
    return UserService.get_all(db)
