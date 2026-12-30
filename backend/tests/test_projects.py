"""Tests for project read and write endpoints (Phase 3 + Phase 4 coverage)."""
from fastapi.testclient import TestClient


def test_list_projects_returns_seeded(seeded_client: TestClient) -> None:
    """GET /api/v1/projects returns the 3 seeded sample projects."""
    response = seeded_client.get("/api/v1/projects")
    assert response.status_code == 200
    projects = response.json()
    assert len(projects) == 3


def test_list_projects_has_creator(seeded_client: TestClient) -> None:
    """Each project has an embedded creator object."""
    response = seeded_client.get("/api/v1/projects")
    for project in response.json():
        assert "creator" in project
        assert "name" in project["creator"]


def test_get_project_by_id(seeded_client: TestClient) -> None:
    """GET /api/v1/projects/{id} returns the matching project."""
    # Get the list first to find a valid ID
    projects = seeded_client.get("/api/v1/projects").json()
    project_id = projects[0]["id"]
    response = seeded_client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    assert response.json()["id"] == project_id


def test_get_project_not_found(seeded_client: TestClient) -> None:
    """GET /api/v1/projects/999 returns HTTP 404."""
    response = seeded_client.get("/api/v1/projects/999")
    assert response.status_code == 404


def test_list_tasks_for_project(seeded_client: TestClient) -> None:
    """GET /api/v1/projects/{id}/tasks returns tasks for a seeded project."""
    projects = seeded_client.get("/api/v1/projects").json()
    project_id = projects[0]["id"]
    response = seeded_client.get(f"/api/v1/projects/{project_id}/tasks")
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) > 0
    for task in tasks:
        assert task["project_id"] == project_id
        assert "assignee" in task
        assert "creator" in task


def test_list_tasks_project_not_found(seeded_client: TestClient) -> None:
    """GET /api/v1/projects/999/tasks returns HTTP 404."""
    response = seeded_client.get("/api/v1/projects/999/tasks")
    assert response.status_code == 404


def test_get_task_detail(seeded_client: TestClient) -> None:
    """GET /api/v1/tasks/{id} returns full task detail with comments list."""
    projects = seeded_client.get("/api/v1/projects").json()
    project_id = projects[0]["id"]
    tasks = seeded_client.get(f"/api/v1/projects/{project_id}/tasks").json()
    task_id = tasks[0]["id"]
    response = seeded_client.get(f"/api/v1/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert "comments" in data
    assert isinstance(data["comments"], list)


def test_get_task_detail_not_found_404(seeded_client: TestClient) -> None:
    """GET /api/v1/tasks/99999 returns HTTP 404 when task does not exist (CHK024).

    # contracts §GET /tasks/{task_id}: Response 404 if task not found
    """
    response = seeded_client.get("/api/v1/tasks/99999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Project write endpoints (T064)
# ---------------------------------------------------------------------------

def test_create_project_returns_201(seeded_client: TestClient) -> None:
    """POST /api/v1/projects with valid body + X-User-Id returns HTTP 201."""
    r = seeded_client.post(
        "/api/v1/projects",
        json={"name": "New Project"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "New Project"
    assert data["creator"]["id"] == 1


def test_create_project_with_description(seeded_client: TestClient) -> None:
    """POST with description populates the description field."""
    r = seeded_client.post(
        "/api/v1/projects",
        json={"name": "With Desc", "description": "A test project"},
        headers={"X-User-Id": "2"},
    )
    assert r.status_code == 201
    assert r.json()["description"] == "A test project"


def test_create_project_missing_name_422(seeded_client: TestClient) -> None:
    """POST without name returns HTTP 422."""
    r = seeded_client.post(
        "/api/v1/projects",
        json={"description": "No name"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 422


def test_create_project_name_too_long_422(seeded_client: TestClient) -> None:
    """POST with name > 100 chars returns HTTP 422."""
    r = seeded_client.post(
        "/api/v1/projects",
        json={"name": "x" * 101},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 422


def test_create_project_whitespace_name_422(seeded_client: TestClient) -> None:
    """POST with whitespace-only name returns HTTP 422."""
    r = seeded_client.post(
        "/api/v1/projects",
        json={"name": "   "},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 422


def test_create_project_missing_user_id_401(seeded_client: TestClient) -> None:
    """POST without X-User-Id header returns HTTP 401."""
    r = seeded_client.post("/api/v1/projects", json={"name": "No Auth"})
    assert r.status_code == 401


def test_create_project_invalid_user_id_401(seeded_client: TestClient) -> None:
    """POST with X-User-Id=99 (not in seeded set) returns HTTP 401."""
    r = seeded_client.post(
        "/api/v1/projects",
        json={"name": "Invalid User"},
        headers={"X-User-Id": "99"},
    )
    assert r.status_code == 401


def test_create_project_appears_in_list(seeded_client: TestClient) -> None:
    """Created project appears in GET /api/v1/projects response."""
    seeded_client.post(
        "/api/v1/projects",
        json={"name": "List Check Project"},
        headers={"X-User-Id": "1"},
    )
    projects = seeded_client.get("/api/v1/projects").json()
    names = [p["name"] for p in projects]
    assert "List Check Project" in names
