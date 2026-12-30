# Low-Level Design: Team Kanban Board

**Branch**: `001-team-kanban-board` | **Date**: 2026-11-24 | **Spec**: [spec.md](../specs/001-team-kanban-board/spec.md) | **HLD**: [hld.md](hld.md)

**Status**: Draft

---

## 1. Overview

This document specifies the internal design of every module in Taskify phase 1 at
class / function / component level. It is the authoritative reference for implementers:
all method signatures, props interfaces, state shapes, SQL DDL, and validation rules
are defined here. Code MUST conform to this document; deviations require an ADR.

**Companion documents**:
- Architecture: [`docs/hld.md`](hld.md)
- Data constraints: [`specs/001-team-kanban-board/data-model.md`](../specs/001-team-kanban-board/data-model.md)
- API contracts: [`specs/001-team-kanban-board/contracts/api.md`](../specs/001-team-kanban-board/contracts/api.md)
- Tech decisions: [`specs/001-team-kanban-board/research.md`](../specs/001-team-kanban-board/research.md)

---

## 2. Backend: Database Layer

### 2.1 DDL

```sql
-- users (seed-only; no INSERT/UPDATE/DELETE via API)
CREATE TABLE users (
  id    INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name  VARCHAR(100)  NOT NULL,
  role  ENUM('product_manager','engineer') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- projects
CREATE TABLE projects (
  id          INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(100)  NOT NULL,
  description TEXT          NULL,
  creator_id  INT           NOT NULL,
  created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_project_creator FOREIGN KEY (creator_id)
    REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- tasks
CREATE TABLE tasks (
  id          INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
  project_id  INT           NOT NULL,
  title       VARCHAR(100)  NOT NULL,
  description TEXT          NULL,
  column      ENUM('todo','in_progress','in_review','done') NOT NULL DEFAULT 'todo',
  assignee_id INT           NOT NULL,
  creator_id  INT           NOT NULL,
  created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_task_project  FOREIGN KEY (project_id)
    REFERENCES projects(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_task_assignee FOREIGN KEY (assignee_id)
    REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_task_creator  FOREIGN KEY (creator_id)
    REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- comments
CREATE TABLE comments (
  id         INT      NOT NULL AUTO_INCREMENT PRIMARY KEY,
  task_id    INT      NOT NULL,
  body       TEXT     NOT NULL,
  author_id  INT      NOT NULL,
  is_edited  BOOLEAN  NOT NULL DEFAULT FALSE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_comment_task   FOREIGN KEY (task_id)
    REFERENCES tasks(id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_comment_author FOREIGN KEY (author_id)
    REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- indexes
CREATE INDEX idx_tasks_project_column ON tasks (project_id, column);
CREATE INDEX idx_tasks_assignee       ON tasks (assignee_id);
CREATE INDEX idx_comments_task_time   ON comments (task_id, created_at);
```

### 2.2 Alembic

- **Migration file**: `backend/alembic/versions/0001_initial_schema.py`
- **env.py imports**: `from app.models import Base` — triggers all model imports via `__init__.py`
- **URL source**: `alembic.ini` `sqlalchemy.url` overridden at runtime from `app/settings.py`
- **Test DB**: `conftest.py` calls `alembic upgrade head` against `TEST_DATABASE_URL` before each test session

---

## 3. Backend: Models (`app/models/`)

All models inherit `Base` from `app/database.py`. Every FK column is paired with a
SQLAlchemy `relationship()` for ORM-level access. `model_config` is NOT set on models —
that belongs to Pydantic schemas.

### `app/models/user.py`

```python
class User(Base):
    __tablename__ = "users"

    id:   Mapped[int]  = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str]  = mapped_column(String(100), nullable=False)
    role: Mapped[str]  = mapped_column(
        Enum("product_manager", "engineer", name="user_role"), nullable=False
    )

    # back-references (not loaded eagerly by default)
    created_projects: Mapped[list["Project"]] = relationship(back_populates="creator")
    assigned_tasks:   Mapped[list["Task"]]    = relationship(
        "Task", foreign_keys="Task.assignee_id", back_populates="assignee"
    )
    created_tasks:    Mapped[list["Task"]]    = relationship(
        "Task", foreign_keys="Task.creator_id", back_populates="creator"
    )
    comments:         Mapped[list["Comment"]] = relationship(back_populates="author")
```

### `app/models/project.py`

```python
class Project(Base):
    __tablename__ = "projects"

    id:          Mapped[int]           = mapped_column(Integer, primary_key=True, autoincrement=True)
    name:        Mapped[str]           = mapped_column(String(100), nullable=False)
    description: Mapped[str | None]    = mapped_column(Text, nullable=True)
    creator_id:  Mapped[int]           = mapped_column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at:  Mapped[datetime]      = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    creator: Mapped["User"]       = relationship("User", back_populates="created_projects")
    tasks:   Mapped[list["Task"]] = relationship("Task", back_populates="project", cascade="all, delete-orphan")
```

### `app/models/task.py`

```python
class Task(Base):
    __tablename__ = "tasks"

    id:          Mapped[int]        = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id:  Mapped[int]        = mapped_column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title:       Mapped[str]        = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    column:      Mapped[str]        = mapped_column(
        Enum("todo", "in_progress", "in_review", "done", name="kanban_column"),
        nullable=False, default="todo"
    )
    assignee_id: Mapped[int]        = mapped_column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    creator_id:  Mapped[int]        = mapped_column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at:  Mapped[datetime]   = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    project:  Mapped["Project"]       = relationship("Project", back_populates="tasks")
    assignee: Mapped["User"]          = relationship("User", foreign_keys=[assignee_id], back_populates="assigned_tasks")
    creator:  Mapped["User"]          = relationship("User", foreign_keys=[creator_id], back_populates="created_tasks")
    comments: Mapped[list["Comment"]] = relationship(
        "Comment", back_populates="task", cascade="all, delete-orphan",
        order_by="Comment.created_at"  # ascending for TaskDetailResponse
    )
```

### `app/models/comment.py`

```python
class Comment(Base):
    __tablename__ = "comments"

    id:        Mapped[int]      = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id:   Mapped[int]      = mapped_column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    body:      Mapped[str]      = mapped_column(Text, nullable=False)
    author_id: Mapped[int]      = mapped_column(Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    is_edited: Mapped[bool]     = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    task:   Mapped["Task"] = relationship("Task", back_populates="comments")
    author: Mapped["User"] = relationship("User", back_populates="comments")
```

---

## 4. Backend: Schemas (`app/schemas/`)

All response schemas use `model_config = ConfigDict(from_attributes=True)` so SQLAlchemy
ORM instances can be passed directly into `response_model` serialization.

### `app/schemas/common.py`

```python
class KanbanColumn(str, Enum):
    TODO       = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW  = "in_review"
    DONE       = "done"

COLUMN_DISPLAY_LABELS: dict[KanbanColumn, str] = {
    KanbanColumn.TODO:        "To Do",
    KanbanColumn.IN_PROGRESS: "In Progress",
    KanbanColumn.IN_REVIEW:   "In Review",
    KanbanColumn.DONE:        "Done",
}
```

### `app/schemas/user.py`

```python
class UserResponse(BaseModel):
    id:   int
    name: str
    role: str
    model_config = ConfigDict(from_attributes=True)
```

### `app/schemas/comment.py` (Phase 2 stub — extended in Phase 6)

```python
# Phase 2 stub: CommentResponse only (required by TaskDetailResponse in Phase 3)
class CommentResponse(BaseModel):
    id:         int
    task_id:    int
    body:       str
    author:     UserResponse
    is_edited:  bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Phase 6 additions (CommentCreate and CommentUpdate added in T072):
class CommentCreate(BaseModel):
    body: Annotated[str, Field(min_length=1, max_length=2000)]

    @field_validator("body", mode="before")
    @classmethod
    def strip_and_require(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Comment body must not be empty or whitespace-only")
        return stripped

class CommentUpdate(BaseModel):
    body: Annotated[str, Field(min_length=1, max_length=2000)]

    @field_validator("body", mode="before")
    @classmethod
    def strip_and_require(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Comment body must not be empty or whitespace-only")
        return stripped
```

### `app/schemas/project.py`

```python
class ProjectCreate(BaseModel):
    name:        Annotated[str, Field(min_length=1, max_length=100)]
    description: Annotated[str | None, Field(max_length=2000)] = None

    @field_validator("name", mode="before")
    @classmethod
    def strip_and_require(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Project name must not be empty or whitespace-only")
        return stripped

class ProjectResponse(BaseModel):
    id:          int
    name:        str
    description: str | None
    creator:     UserResponse
    created_at:  datetime
    model_config = ConfigDict(from_attributes=True)
```

### `app/schemas/task.py`

```python
class TaskCreate(BaseModel):
    title:       Annotated[str, Field(min_length=1, max_length=100)]
    description: Annotated[str | None, Field(max_length=2000)] = None
    assignee_id: Annotated[int, Field(ge=1, le=5)]

    @field_validator("title", mode="before")
    @classmethod
    def strip_and_require(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Task title must not be empty or whitespace-only")
        return stripped

class TaskUpdate(BaseModel):
    title:       Annotated[str | None, Field(min_length=1, max_length=100)] = None
    description: Annotated[str | None, Field(max_length=2000)]              = None
    column:      KanbanColumn | None                                         = None
    assignee_id: Annotated[int | None, Field(ge=1, le=5)]                   = None

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        stripped = v.strip()
        if not stripped:
            raise ValueError("Task title must not be empty or whitespace-only")
        return stripped

    @model_validator(mode="after")
    def at_least_one_field(self) -> "TaskUpdate":
        if all(f is None for f in [self.title, self.description, self.column, self.assignee_id]):
            raise ValueError("At least one field (title, description, column, assignee_id) must be provided")
        return self

class TaskResponse(BaseModel):
    id:          int
    project_id:  int
    title:       str
    description: str | None
    column:      KanbanColumn
    assignee:    UserResponse
    creator:     UserResponse
    created_at:  datetime
    model_config = ConfigDict(from_attributes=True)

class TaskDetailResponse(TaskResponse):
    # CommentResponse imported from schemas/comment.py (Phase 2 stub T018a)
    comments: list[CommentResponse] = []
```

### `app/schemas/health.py`

```python
class HealthResponse(BaseModel):
    status: str  # "ok"
    db:     str  # "ok" | "error"
```

---

## 5. Backend: Repositories (`app/repositories/`)

Repositories are the **only** layer that touches the database session. They accept a
`Session` and return model instances or `None`. No business logic here.

### `app/repositories/user.py`

```python
class UserRepository:
    @staticmethod
    def get_all(db: Session) -> list[User]:
        """Return all 5 users ordered by id ascending."""

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        """Return User with given id, or None if not found."""
```

### `app/repositories/project.py`

```python
class ProjectRepository:
    @staticmethod
    def get_all(db: Session) -> list[Project]:
        """Return all projects ordered by created_at DESC."""

    @staticmethod
    def get_by_id(db: Session, project_id: int) -> Project | None:
        """Return Project with given id, or None."""

    @staticmethod
    def create(db: Session, name: str, description: str | None, creator_id: int) -> Project:
        """Insert a new project row and return the hydrated instance."""
```

### `app/repositories/task.py`

```python
class TaskRepository:
    @staticmethod
    def get_by_project(db: Session, project_id: int) -> list[Task]:
        """Return all tasks for a project ordered by created_at ASC.
        Eagerly joins assignee and creator to avoid N+1 on board render."""

    @staticmethod
    def get_by_id(db: Session, task_id: int) -> Task | None:
        """Return Task with joined assignee, creator, and comments (asc order), or None."""

    @staticmethod
    def create(
        db: Session,
        project_id: int,
        title: str,
        description: str | None,
        assignee_id: int,
        creator_id: int,
    ) -> Task:
        """Insert task with column=todo and return hydrated instance."""

    @staticmethod
    def update(db: Session, task: Task, **fields: Any) -> Task:
        """Apply partial field updates to task; flush and return updated instance.
        Caller is responsible for passing only validated fields."""
```

### `app/repositories/comment.py`

```python
class CommentRepository:
    @staticmethod
    def get_by_task(db: Session, task_id: int) -> list[Comment]:
        """Return all comments for a task ordered by created_at ASC.
        Eagerly joins author."""

    @staticmethod
    def get_by_id(db: Session, comment_id: int) -> Comment | None:
        """Return Comment with joined author, or None."""

    @staticmethod
    def create(db: Session, task_id: int, body: str, author_id: int) -> Comment:
        """Insert comment with is_edited=False and return hydrated instance."""

    @staticmethod
    def update_body(db: Session, comment: Comment, new_body: str) -> Comment:
        """Set comment.body = new_body and comment.is_edited = True; flush and return."""

    @staticmethod
    def delete(db: Session, comment: Comment) -> None:
        """Hard-delete comment row. No soft-delete."""
```

---

## 6. Backend: Services (`app/services/`)

Services orchestrate repositories and enforce business rules. They MUST NOT import or
call the database session directly — that is passed in from the route layer.

### `app/services/user.py`

```python
class UserService:
    @staticmethod
    def get_all(db: Session) -> list[User]:
        """Delegate to UserRepository.get_all."""

    @staticmethod
    def get_by_id_or_401(db: Session, user_id: int) -> User:
        """Return User or raise HTTPException(401) if not found.
        Used by deps.py to resolve X-User-Id."""
```

### `app/services/project.py`

```python
class ProjectService:
    @staticmethod
    def get_all(db: Session) -> list[Project]:
        """Return all projects. Delegates to ProjectRepository.get_all."""

    @staticmethod
    def get_by_id_or_404(db: Session, project_id: int) -> Project:
        """Return Project or raise HTTPException(404)."""

    @staticmethod
    def create(db: Session, data: ProjectCreate, creator: User) -> Project:
        """Create project; creator is the resolved current user from deps.py."""
```

### `app/services/task.py`

```python
class TaskService:
    @staticmethod
    def get_by_project_or_404(db: Session, project_id: int) -> list[Task]:
        """Verify project exists (404 if not), then return its tasks."""

    @staticmethod
    def get_by_id_or_404(db: Session, task_id: int) -> Task:
        """Return Task with comments, or raise HTTPException(404)."""

    @staticmethod
    def create(db: Session, project_id: int, data: TaskCreate, creator: User) -> Task:
        """Verify project exists (404). Set column=todo, creator_id from resolved user.
        Verify assignee_id is a valid seeded user (422 if not)."""

    @staticmethod
    def update(db: Session, task_id: int, data: TaskUpdate) -> Task:
        """Get task (404), apply non-None fields from TaskUpdate, persist, return."""
```

### `app/services/comment.py`

```python
class CommentService:
    @staticmethod
    def get_by_task_or_404(db: Session, task_id: int) -> list[Comment]:
        """Verify task exists (404 if not), return comments asc."""

    @staticmethod
    def get_by_id_or_404(db: Session, comment_id: int) -> Comment:
        """Return Comment or raise HTTPException(404)."""

    @staticmethod
    def create(db: Session, task_id: int, data: CommentCreate, author: User) -> Comment:
        """Verify task exists (404). Insert comment attributed to author."""

    @staticmethod
    def update_body(db: Session, comment_id: int, data: CommentUpdate) -> Comment:
        """Get comment (404), set body + is_edited=True, persist, return."""

    @staticmethod
    def delete(db: Session, comment_id: int) -> None:
        """Get comment (404), hard-delete."""
```

---

## 7. Backend: Dependency Injection (`app/api/deps.py`)

```python
def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and ensure close on exit.
    Usage: db: Session = Depends(get_db)"""

def get_current_user(
    x_user_id: Annotated[int, Header(alias="X-User-Id")],
    db: Session = Depends(get_db),
) -> User:
    """Resolve X-User-Id header to a User object.
    Raises HTTP 401 if header is missing, non-integer, or ID not in seeded users (1–5).
    Usage on write endpoints: current_user: User = Depends(get_current_user)"""
```

---

## 8. Backend: Route Handlers (`app/api/routes/`)

Function signatures only. Full docstrings required in implementation (Constitution Principle IV).

### `app/api/routes/health.py`

```python
router = APIRouter(tags=["health"])

@router.get("/health", response_model=HealthResponse)
def get_health(db: Session = Depends(get_db)) -> HealthResponse:
    """Return {status: ok, db: ok|error}. DB status probed with a lightweight SELECT 1."""
```

### `app/api/routes/users.py`

```python
router = APIRouter(prefix="/api/v1", tags=["users"])

@router.get("/users", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)) -> list[User]:
    """Return all 5 seeded users. No auth required."""
```

### `app/api/routes/projects.py`

```python
router = APIRouter(prefix="/api/v1", tags=["projects"])

@router.get("/projects", response_model=list[ProjectResponse])
def list_projects(db: Session = Depends(get_db)) -> list[Project]:
    """Return all projects ordered by created_at DESC. No auth required."""

@router.post("/projects", response_model=ProjectResponse, status_code=201)
def create_project(
    data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    """Create project. Requires X-User-Id."""

@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)) -> Project:
    """Return single project or 404. No auth required."""
```

### `app/api/routes/tasks.py`

```python
router = APIRouter(prefix="/api/v1", tags=["tasks"])

@router.get("/projects/{project_id}/tasks", response_model=list[TaskResponse])
def list_tasks(project_id: int, db: Session = Depends(get_db)) -> list[Task]:
    """Return tasks for project ordered by created_at ASC. 404 if project missing."""

@router.post("/projects/{project_id}/tasks", response_model=TaskResponse, status_code=201)
def create_task(
    project_id: int,
    data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    """Create task in project. column=todo. Requires X-User-Id."""

@router.get("/tasks/{task_id}", response_model=TaskDetailResponse)
def get_task(task_id: int, db: Session = Depends(get_db)) -> Task:
    """Return task with all comments (asc). 404 if not found. No auth required."""

@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Task:
    """Partial update. At least one field required. Requires X-User-Id."""
```

### `app/api/routes/comments.py`

```python
router = APIRouter(prefix="/api/v1", tags=["comments"])

@router.get("/tasks/{task_id}/comments", response_model=list[CommentResponse])
def list_comments(task_id: int, db: Session = Depends(get_db)) -> list[Comment]:
    """Return comments for task asc. 404 if task missing. No auth required."""

@router.post("/tasks/{task_id}/comments", response_model=CommentResponse, status_code=201)
def create_comment(
    task_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Comment:
    """Add comment to task. Requires X-User-Id."""

@router.patch("/comments/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    data: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Comment:
    """Edit comment body. Sets is_edited=True. Requires X-User-Id."""

@router.delete("/comments/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Hard-delete comment. Requires X-User-Id."""
```

---

## 9. Backend: App Factory (`app/main.py`)

```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """On startup: run alembic upgrade head, then seed_data.run_seed(db).
    On shutdown: nothing required for phase 1."""

app = FastAPI(title="Taskify API", version="1.0.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(users_router)
app.include_router(projects_router)
app.include_router(tasks_router)
app.include_router(comments_router)

# Global exception handler: suppress stack traces; return generic 500 to client
@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
```

---

## 10. Backend: Seed Data (`backend/seed/seed_data.py`)

```python
USERS: list[dict] = [
    {"id": 1, "name": "Alice Chen",   "role": "product_manager"},
    {"id": 2, "name": "Bob Kumar",    "role": "engineer"},
    {"id": 3, "name": "Carol Santos", "role": "engineer"},
    {"id": 4, "name": "David Park",   "role": "engineer"},
    {"id": 5, "name": "Eva Müller",   "role": "engineer"},
]

SAMPLE_PROJECTS: list[dict] = [
    # 3 projects with representative tasks distributed across all 4 columns
    {"name": "Mobile App Redesign",   "description": "Redesign the core mobile flows.",        "creator_id": 1},
    {"name": "API Performance Audit", "description": "Identify and fix slow endpoints.",         "creator_id": 1},
    {"name": "Design System v2",      "description": "Unified component library for all apps.", "creator_id": 1},
]

def run_seed(db: Session) -> None:
    """Idempotent: check if users exist; skip if already seeded.
    Insert users → projects → tasks distributed across columns."""
```

**Task distribution** (representative, one task per column per project minimum):

| Project | To Do | In Progress | In Review | Done |
|---------|-------|-------------|-----------|------|
| Mobile App Redesign | Onboarding flow | Design login screen | Write unit tests | Update nav icons |
| API Performance Audit | Add DB indexes | Profile endpoints | Review PR #42 | Cache user list |
| Design System v2 | Document tokens | Build button variants | Accessibility audit | Publish v2 alpha |

---

## 11. Backend: Settings (`app/settings.py`)

```python
class Settings(BaseSettings):
    DATABASE_URL:      str  # mysql+pymysql://taskify:taskify@mysql:3306/taskify
    TEST_DATABASE_URL: str  # mysql+pymysql://taskify:taskify@mysql:3306/taskify_test
    DATABASE_ECHO:     bool = False  # set True in dev to log SQL queries

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
```

---

## 12. Frontend: Routing

```
/                        → ProjectsPage   (requires identity selected)
/projects/:projectId     → BoardPage      (requires identity selected)
```

**Identity guard**: If no user is selected in `userStore`, both routes redirect to
the `UserSelector` overlay. Identity selection does not change the URL.

---

## 13. Frontend: State Management (`src/store/userStore.ts`)

```typescript
interface CurrentUser {
  id:   number;  // 1–5
  name: string;
  role: "product_manager" | "engineer";
}

interface UserStore {
  currentUser: CurrentUser | null;
  setCurrentUser: (user: CurrentUser) => void;
  clearCurrentUser: () => void;
}
```

**Persistence**: `sessionStorage` key `"taskify_user"`. Lost on tab close; persists
across in-tab navigation and refreshes (SC-006: data persists for the browser session).

**Implementation**: Zustand store with `persist` middleware targeting `sessionStorage`.

---

## 14. Frontend: API Client (`src/lib/apiClient.ts`)

This module configures the generated `client` singleton (exported by `src/client/services.gen.ts`)
by attaching request and response interceptors. It does **not** create a new client — the
generated file calls `createClient(createConfig())` once; this module just decorates it.

```typescript
import { client } from '../client/services.gen'
import { useUserStore } from '../store/userStore'

// Inject X-User-Id on every outgoing request when an identity is selected.
client.interceptors.request.use((request) => {
  const { currentUser } = useUserStore.getState()
  if (currentUser !== null) {
    request.headers.set('X-User-Id', String(currentUser.id))
  }
  return request
})

// Clear stale user identity on 401 so the UserSelector gate is shown again.
client.interceptors.response.use((response) => {
  if (response.status === 401) {
    useUserStore.getState().clearCurrentUser()
  }
  return response
})

/**
 * Extract a human-readable error message from a FastAPI 422 / error response.
 * Falls back to a generic message if the response body cannot be parsed.
 */
export async function extractApiError(response: Response): Promise<string>
```

**Usage pattern**: Import as a side-effect in `src/main.tsx` (`import './lib/apiClient'`) so
interceptors are registered before the first component renders. There is no named `apiClient`
export — all API calls go through the generated service functions in `src/client/`.

**Note**: `src/main.tsx` must import this module as a side-effect before any component tree
renders to ensure the interceptors are attached to the generated `client` singleton.

---

## 15. Frontend: Hooks

Each hook encapsulates data fetching via the generated `@hey-api/client-fetch` client.
Read hooks return `{ data, isLoading, error, refetch }`. Mutation operations (create/update)
are performed in form components (`ProjectForm`, `TaskForm`) and page handlers (`BoardPage`)
using the generated service functions imported directly from `'../client'`.

### `src/hooks/useCurrentUser.ts`

```typescript
function useCurrentUser(): {
  currentUser: CurrentUser | null;
  setCurrentUser: (user: CurrentUser) => void;
  clearCurrentUser: () => void;
}
```

### `src/hooks/useProjects.ts`

```typescript
function useProjects(): {
  projects: ProjectResponse[];
  isLoading: boolean;
  error: string | null;
  refetch: () => void;
}
```

### `src/hooks/useTasks.ts`

```typescript
function useTasks(projectId: number): {
  tasks: TaskResponse[];
  isLoading: boolean;
  error: string | null;
  refetch: () => void;
}
```

### `src/hooks/useComments.ts`

```typescript
function useComments(taskId: number): {
  comments: CommentResponse[];
  isLoading: boolean;
  error: string | null;
  refetch: () => void;
  addComment:    (body: string) => Promise<CommentResponse>;
  editComment:   (commentId: number, body: string) => Promise<CommentResponse>;
  deleteComment: (commentId: number) => Promise<void>;
}
```

### `src/hooks/useUsers.ts`

```typescript
function useUsers(): {
  users: UserResponse[];
  isLoading: boolean;
}
```

Used by `TaskForm` and `TaskDetail` to populate the assignee dropdown with the five
predefined team members (FR-012). Calls `GET /api/v1/users` via the generated client.

---

## 16. Frontend: Component Tree and Props

### `src/App.tsx`

```typescript
// Layout wrapper — renders IdentityBadge above router outlet on every page
function App(): JSX.Element
```

### Pages

```typescript
// src/pages/ProjectsPage.tsx
function ProjectsPage(): JSX.Element
// Renders: ProjectList + ProjectForm (create new project)

// src/pages/BoardPage.tsx
// Route: /projects/:projectId
function BoardPage(): JSX.Element
// Renders: KanbanBoard for the given projectId
```

### Board components (`src/components/board/`)

```typescript
interface KanbanBoardProps {
  projectId: number;
}
function KanbanBoard(props: KanbanBoardProps): JSX.Element
// Fetches tasks via useTasks(projectId); groups by column; renders 4 KanbanColumns

interface KanbanColumnProps {
  column:    KanbanColumn;      // "todo" | "in_progress" | "in_review" | "done"
  label:     string;            // "To Do" | "In Progress" | "In Review" | "Done"
  tasks:     TaskResponse[];
  onMoveTask: (taskId: number, targetColumn: KanbanColumn) => void;
  onOpenTask: (task: TaskResponse) => void;
}
function KanbanColumn(props: KanbanColumnProps): JSX.Element

interface TaskCardProps {
  task:       TaskResponse;
  onMove:     (targetColumn: KanbanColumn) => void;
  onOpen:     () => void;
}
function TaskCard(props: TaskCardProps): JSX.Element
// Displays: task.title, task.assignee.name, task.creator.name (FR-007a)
// Column selector dropdown for moving task (FR-006)
```

### Task components (`src/components/tasks/`)

```typescript
interface TaskDetailData {
  id:          number;
  title:       string;
  description: string | null;
  column:      string;
  assignee:    UserResponse;
  creator:     UserResponse;
  created_at:  string;
}

interface TaskDetailProps {
  task:      TaskDetailData;   // task object provided by parent (BoardPage)
  onClose:   () => void;
  onUpdate?: (taskId: number, data: { title?: string; description?: string | null; assignee_id?: number }) => Promise<void>;
}
function TaskDetail(props: TaskDetailProps): JSX.Element
// Parent (BoardPage) fetches GET /api/v1/tasks/{taskId} and passes the result
// as the task prop; TaskDetail does not fetch data itself.
// onUpdate wires inline edit (title, description) and reassignment to BoardPage's
// handleUpdateTask handler which calls PATCH /api/v1/tasks/{taskId}.

interface TaskFormProps {
  projectId: number;
  task?:     TaskResponse;      // present for edit mode; absent for create
  onSuccess: (task: TaskResponse) => void;
  onCancel:  () => void;
}
function TaskForm(props: TaskFormProps): JSX.Element
// Renders title, description, assignee dropdown
// Validation: title required + max 100; description max 2000; assignee required

interface CommentListProps {
  taskId: number;
}
function CommentList(props: CommentListProps): JSX.Element
// Renders comment thread + add-comment input
// Each comment shows: body, author.name, created_at, is_edited indicator
// Edit inline; delete triggers ConfirmDialog
```

### Project components (`src/components/projects/`)

```typescript
interface ProjectListProps {
  projects:  ProjectResponse[];
  onSelect:  (project: ProjectResponse) => void;
}
function ProjectList(props: ProjectListProps): JSX.Element

interface ProjectFormProps {
  onSuccess: (project: ProjectResponse) => void;
  onCancel:  () => void;
}
function ProjectForm(props: ProjectFormProps): JSX.Element
// Validation: name required + max 100; description optional max 2000
```

### UI primitives (`src/components/ui/`)

```typescript
interface UserSelectorProps {
  onSelect: (user: CurrentUser) => void;
}
function UserSelector(props: UserSelectorProps): JSX.Element
// Fetches GET /api/v1/users; renders 5-user picker
// Shown as a blocking overlay until a user is selected (FR-001)

interface IdentityBadgeProps {}
function IdentityBadge(props: IdentityBadgeProps): JSX.Element
// Persistent header component (FR-014)
// Displays: currentUser.name + currentUser.role badge
// "Switch User" button opens UserSelector as an overlay without navigating away

interface EmptyStateProps {
  message: string;
}
function EmptyState(props: EmptyStateProps): JSX.Element
// Generic empty-state display (used in columns with no tasks, task with no comments)

interface ConfirmDialogProps {
  message:    string;
  onConfirm:  () => void;
  onCancel:   () => void;
}
function ConfirmDialog(props: ConfirmDialogProps): JSX.Element
// Used before comment deletion (FR-008b: confirmation prompt required)
```

---

## 17. Frontend: Validation Rules (Client-Side)

Client-side validation is a UX convenience only — the server enforces the same rules.

| Field | Rule |
|-------|------|
| Project name | Required; max 100 chars; trim before check |
| Task title | Required; max 100 chars; trim before check |
| Task description | Optional; max 2000 chars |
| Task assignee | Required; must select from dropdown |
| Comment body | Required; non-whitespace; max 2000 chars |

Inline error messages appear below each field on submit failure (SC-007: within 1 s).

---

## 18. Frontend: Error Handling

| Scenario | Handling |
|----------|----------|
| 422 from API | Parse `detail` array; map `loc[1]` to field name; display inline |
| 401 from API | Show "Please select your identity" toast; open UserSelector |
| 404 from API | Show "Not found" error state in component |
| Network error | Show generic "Something went wrong. Please try again." toast |
| Empty columns | Render `EmptyState` component with appropriate message |
| No comments | Render `EmptyState` with "No comments yet" message (FR, US4 edge case) |

---

## 19. Frontend: Generated Client Notes

- Located at `src/client/` — never hand-edited
- Regenerated via `npm run generate-client` with backend running on port 8000
- Listed in `.eslintignore` and `.prettierignore` to prevent linting of generated code
- Hooks and components import generated service functions directly from `'../client'` (or `'../../client'`); `src/lib/apiClient.ts` is imported as a side-effect in `main.tsx` to register interceptors on the shared `client` singleton
- Committed to repo so CI frontend steps can run without a live backend

---

## 20. Backend: Test Structure (`backend/tests/`)

### `conftest.py`

```python
@pytest.fixture(scope="session")
def engine() -> Generator[Engine, None, None]:
    """Create test engine from TEST_DATABASE_URL; run alembic upgrade head."""

@pytest.fixture
def db(engine: Engine) -> Generator[Session, None, None]:
    """Yield a session wrapped in a transaction rolled back after each test."""

@pytest.fixture
def client(db: Session) -> TestClient:
    """Yield httpx TestClient with db dependency overridden."""

@pytest.fixture
def seeded_db(db: Session) -> Session:
    """Call run_seed(db) and return db. Use for tests that need data."""
```

### Test file responsibilities

| File | Covers |
|------|--------|
| `test_health.py` | GET /health — db up and simulated db-down |
| `test_users.py` | GET /api/v1/users — all 5 returned |
| `test_projects.py` | GET/POST /api/v1/projects, GET /api/v1/projects/{id} — happy path + 404 + 422 |
| `test_tasks.py` | GET/POST /projects/{id}/tasks, GET/PATCH /tasks/{id} — column moves, validation |
| `test_comments.py` | GET/POST comments, PATCH/DELETE — is_edited flag, 401 on missing header, 404 |
