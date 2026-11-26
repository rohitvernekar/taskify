"""Database access layer for the Project entity."""
from sqlalchemy.orm import Session, joinedload

from app.models.project import Project
from app.schemas.project import ProjectCreate


class ProjectRepository:
    """Repository for project read and write operations."""

    @staticmethod
    def get_all(db: Session) -> list[Project]:
        """Return all projects ordered by created_at descending."""
        return db.query(Project).order_by(Project.created_at.desc()).all()

    @staticmethod
    def get_by_id(db: Session, project_id: int) -> Project | None:
        """Return the project with the given id, or None if not found."""
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def create(db: Session, data: ProjectCreate, creator_id: int) -> Project:
        """Insert a new project row and return it with creator loaded."""
        from sqlalchemy.orm import joinedload  # noqa: PLC0415

        project = Project(
            name=data.name,
            description=data.description,
            creator_id=creator_id,
        )
        db.add(project)
        db.flush()  # assigns PK without committing
        project_id = project.id
        db.commit()
        # Re-fetch with joinedload so the creator relationship is populated
        # before the session closes and the response schema accesses it.
        created: Project = (
            db.query(Project)
            .options(joinedload(Project.creator))
            .filter(Project.id == project_id)
            .one()
        )
        return created
