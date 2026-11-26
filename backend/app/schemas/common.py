"""Shared enum types used across multiple domain schemas."""
from enum import Enum


class KanbanColumn(str, Enum):
    """The four fixed Kanban columns in left-to-right display order."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"


COLUMN_DISPLAY_LABELS: dict[KanbanColumn, str] = {
    KanbanColumn.TODO: "To Do",
    KanbanColumn.IN_PROGRESS: "In Progress",
    KanbanColumn.IN_REVIEW: "In Review",
    KanbanColumn.DONE: "Done",
}
