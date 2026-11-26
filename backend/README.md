# Taskify Backend

FastAPI REST API for the Team Kanban Board feature. Provides all project, task, and comment
endpoints consumed by the React frontend.

## Tech Stack

- **Python 3.12** · **FastAPI** · **Pydantic v2** (validation + serialization)
- **SQLAlchemy 2.0** (sync ORM) · **Alembic** (migrations) · **PyMySQL** driver
- **MySQL 8** (data store)
- **uv** (dependency management)

## Local Setup (Docker Compose — recommended)

```bash
# From repo root — starts mysql, backend, and frontend together
docker compose up
```

Backend is available at **http://localhost:8000**.  
Interactive API docs: **http://localhost:8000/docs**

## Local Setup (manual, without Docker)

```bash
cd backend

# Create .env from example (edit DATABASE_URL to point at a local MySQL instance)
cp .env.example .env

# Install dependencies
uv sync

# Apply migrations
alembic upgrade head

# Start dev server (hot-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Running Tests

Tests require a running MySQL instance. The easiest way is via Docker Compose:

```bash
docker compose exec backend pytest -v
```

Or, locally (after `uv sync`):

```bash
# Ensure TEST_DATABASE_URL in .env points at an empty MySQL database
pytest -v
```

## API Contract Reference

Full request/response schemas: [`specs/001-team-kanban-board/contracts/api.md`](../specs/001-team-kanban-board/contracts/api.md)

## Key Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check (no auth) |
| GET | `/api/v1/users` | List all 5 predefined users |
| GET | `/api/v1/projects` | List all projects |
| POST | `/api/v1/projects` | Create a project (X-User-Id required) |
| GET | `/api/v1/projects/{id}/tasks` | List tasks for a project |
| POST | `/api/v1/projects/{id}/tasks` | Create a task (X-User-Id required) |
| GET | `/api/v1/tasks/{id}` | Task detail with comments |
| PATCH | `/api/v1/tasks/{id}` | Update task (column, title, assignee…) |
| GET | `/api/v1/tasks/{id}/comments` | List comments |
| POST | `/api/v1/tasks/{id}/comments` | Add a comment |
| PATCH | `/api/v1/comments/{id}` | Edit a comment |
| DELETE | `/api/v1/comments/{id}` | Delete a comment |

## Authentication

This phase uses a simplified header-based identity mechanism. Include `X-User-Id: <1-5>` on all
write requests. The value must match one of the five seeded user IDs. See
[ADR-0001](../docs/adr/ADR-0001-x-user-id-auth.md) for the rationale and planned phase-2 migration.

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── deps.py          # get_db, get_current_user dependencies
│   │   └── routes/          # One module per resource
│   ├── models/              # SQLAlchemy ORM models
│   ├── repositories/        # DB access layer
│   ├── schemas/             # Pydantic request/response schemas
│   ├── services/            # Business logic
│   ├── database.py          # Engine + SessionLocal
│   ├── main.py              # App factory + lifespan (migrations + seed)
│   └── settings.py          # pydantic-settings config
├── alembic/                 # Migrations
├── seed/                    # Idempotent seed data
├── tests/                   # pytest test suite
├── .env.example
└── pyproject.toml
```

## Operational Notes

- Migrations run automatically on startup via `alembic upgrade head` in the lifespan handler.
- Seed data is idempotent — safe to restart the container.
- `DATABASE_ECHO=true` in `.env` enables SQL query logging for debugging.
