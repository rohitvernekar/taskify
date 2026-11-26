"""Business logic layer for the Project domain."""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.project import Project
from app.repositories.project import ProjectRepository
from app.schemas.project import ProjectCreate


class ProjectService:
    """Service for project-related operations."""

    @staticmethod
    def get_all(db: Session) -> list[Project]:
        """Return all projects ordered by creation date descending."""
        return ProjectRepository.get_all(db)

    @staticmethod
    def get_by_id_or_404(db: Session, project_id: int) -> Project:
        """Return the project with the given id.

        Raises HTTP 404 if not found.
        """
        project = ProjectRepository.get_by_id(db, project_id)
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")
        return project

    @staticmethod
    def create_project(
        db: Session, data: ProjectCreate, creator_id: int
    ) -> Project:
        """Create a new project owned by creator_id."""
        return ProjectRepository.create(db, data, creator_id)
