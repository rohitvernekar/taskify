"""Idempotent seed data: 5 users + 3 sample projects + representative tasks."""
from sqlalchemy.orm import Session

from app.models.comment import Comment  # noqa: F401 — ensure model is registered
from app.models.project import Project
from app.models.task import Task
from app.models.user import User

USERS = [
    {"id": 1, "name": "Alice Chen", "role": "product_manager"},
    {"id": 2, "name": "Bob Kumar", "role": "engineer"},
    {"id": 3, "name": "Carol Santos", "role": "engineer"},
    {"id": 4, "name": "David Park", "role": "engineer"},
    {"id": 5, "name": "Eva Müller", "role": "engineer"},
]

SAMPLE_PROJECTS = [
    {
        "name": "Mobile App Redesign",
        "description": "Redesign the core mobile flows for improved user experience.",
        "creator_id": 1,
        "tasks": [
            {"title": "Define navigation structure", "description": "Map out the app's nav hierarchy", "column": "todo", "assignee_id": 2, "creator_id": 1},
            {"title": "Design login screen", "description": "Figma mockups for login and onboarding", "column": "in_progress", "assignee_id": 2, "creator_id": 1},
            {"title": "Write unit tests for auth", "description": "Cover happy path and error states", "column": "in_review", "assignee_id": 3, "creator_id": 2},
            {"title": "Update nav icons", "description": "Replace legacy icon set with new design system", "column": "done", "assignee_id": 4, "creator_id": 1},
        ],
    },
    {
        "name": "API Performance Audit",
        "description": "Identify and fix slow endpoints causing user-facing latency.",
        "creator_id": 1,
        "tasks": [
            {"title": "Add database indexes", "description": "Profile query plans and add missing indexes", "column": "todo", "assignee_id": 3, "creator_id": 1},
            {"title": "Profile API endpoints", "description": "Use cProfile + py-spy to find hot spots", "column": "in_progress", "assignee_id": 4, "creator_id": 2},
            {"title": "Review caching PR", "description": "PR #42: Redis cache layer for user data", "column": "in_review", "assignee_id": 5, "creator_id": 3},
            {"title": "Cache user list endpoint", "description": "Implemented Redis cache with 5 min TTL", "column": "done", "assignee_id": 2, "creator_id": 4},
        ],
    },
    {
        "name": "Design System v2",
        "description": "Unified component library for all Taskify applications.",
        "creator_id": 1,
        "tasks": [
            {"title": "Document design tokens", "description": "Colors, spacing, typography scales", "column": "todo", "assignee_id": 5, "creator_id": 1},
            {"title": "Build button variants", "description": "Primary, secondary, danger, ghost states", "column": "in_progress", "assignee_id": 3, "creator_id": 2},
            {"title": "Accessibility audit", "description": "WCAG 2.1 AA compliance check on all components", "column": "in_review", "assignee_id": 4, "creator_id": 3},
            {"title": "Publish v2 alpha", "description": "NPM publish to internal registry", "column": "done", "assignee_id": 2, "creator_id": 1},
        ],
    },
]


def seed_database(db: Session) -> None:
    """Seed users and sample projects idempotently.

    Checks if users already exist before inserting. Safe to call on every startup.
    """
    # Check if already seeded
    if db.query(User).count() > 0:
        return

    # Insert users with explicit IDs
    for user_data in USERS:
        user = User(**user_data)
        db.add(user)
    db.flush()  # Assign IDs before creating projects

    # Insert projects and tasks
    # Use dict access (not pop) to avoid mutating the module-level SAMPLE_PROJECTS list,
    # which would cause repeated seed calls to skip tasks on second and later invocations.
    for project_data in SAMPLE_PROJECTS:
        tasks_data = project_data.get("tasks", [])
        project = Project(
            name=project_data["name"],
            description=project_data.get("description"),
            creator_id=project_data["creator_id"],
        )
        db.add(project)
        db.flush()  # Get project.id

        for task_data in tasks_data:
            task = Task(project_id=project.id, **task_data)
            db.add(task)

    db.commit()
