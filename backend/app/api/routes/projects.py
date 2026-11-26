"""Project endpoints — read and write."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.project import ProjectService

router = APIRouter(prefix="/api/v1", tags=["projects"])


@router.get("/projects", response_model=list[ProjectResponse])
def list_projects(db: Session = Depends(get_db)) -> list[Project]:
    """Return all projects ordered by creation date descending.

    No authentication required.
    """
    return ProjectService.get_all(db)


@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)) -> Project:
    """Return a single project by ID.

    Returns HTTP 404 if the project does not exist.
    No authentication required.
    """
    return ProjectService.get_by_id_or_404(db, project_id)


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    body: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    """Create a new project.

    Requires X-User-Id header (valid seeded user ID 1–5).
    Returns HTTP 201 with the created project.
    Returns HTTP 401 if X-User-Id is missing or invalid.
    Returns HTTP 422 if the request body fails validation.
    """
    return ProjectService.create_project(db, body, current_user.id)
