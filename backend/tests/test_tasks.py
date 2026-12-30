"""Tests for task write endpoints (Phase 4 creation + Phase 5 PATCH coverage)."""
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _first_project_id(client: TestClient) -> int:
    projects = client.get("/api/v1/projects").json()
    return int(projects[0]["id"])


def _create_task(client: TestClient, project_id: int, **overrides: object) -> dict:  # type: ignore[type-arg]
    payload = {"title": "Test Task", "assignee_id": 2, **overrides}
    return client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json=payload,
        headers={"X-User-Id": "1"},
    )  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Task creation (T065)
# ---------------------------------------------------------------------------

def test_create_task_returns_201(seeded_client: TestClient) -> None:
    """POST with valid body returns HTTP 201 with column='todo'."""
    project_id = _first_project_id(seeded_client)
    r = _create_task(seeded_client, project_id, title="New Feature")
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "New Feature"
    assert data["column"] == "todo"
    assert data["assignee"]["id"] == 2
    assert data["creator"]["id"] == 1


def test_create_task_new_task_in_todo(seeded_client: TestClient) -> None:
    """New tasks always land in the todo column regardless of request."""
    project_id = _first_project_id(seeded_client)
    r = _create_task(seeded_client, project_id)
    assert r.json()["column"] == "todo"


def test_create_task_empty_title_422(seeded_client: TestClient) -> None:
    """POST with empty title returns HTTP 422."""
    project_id = _first_project_id(seeded_client)
    r = _create_task(seeded_client, project_id, title="")
    assert r.status_code == 422


def test_create_task_whitespace_title_422(seeded_client: TestClient) -> None:
    """POST with whitespace-only title returns HTTP 422."""
    project_id = _first_project_id(seeded_client)
    r = _create_task(seeded_client, project_id, title="   ")
    assert r.status_code == 422


def test_create_task_long_title_422(seeded_client: TestClient) -> None:
    """POST with title > 100 chars returns HTTP 422."""
    project_id = _first_project_id(seeded_client)
    r = _create_task(seeded_client, project_id, title="x" * 101)
    assert r.status_code == 422


def test_create_task_missing_assignee_422(seeded_client: TestClient) -> None:
    """POST without assignee_id returns HTTP 422."""
    project_id = _first_project_id(seeded_client)
    r = seeded_client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={"title": "Task"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 422


def test_create_task_assignee_out_of_range_422(seeded_client: TestClient) -> None:
    """POST with assignee_id=6 (outside seeded range) returns HTTP 422."""
    project_id = _first_project_id(seeded_client)
    r = _create_task(seeded_client, project_id, assignee_id=6)
    assert r.status_code == 422


def test_create_task_missing_user_id_401(seeded_client: TestClient) -> None:
    """POST without X-User-Id header returns HTTP 401."""
    project_id = _first_project_id(seeded_client)
    r = seeded_client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={"title": "Task", "assignee_id": 1},
    )
    assert r.status_code == 401


def test_create_task_invalid_user_id_401(seeded_client: TestClient) -> None:
    """POST with X-User-Id=99 (not seeded) returns HTTP 401."""
    project_id = _first_project_id(seeded_client)
    r = seeded_client.post(
        f"/api/v1/projects/{project_id}/tasks",
        json={"title": "Task", "assignee_id": 1},
        headers={"X-User-Id": "99"},
    )
    assert r.status_code == 401


def test_create_task_project_not_found_404(seeded_client: TestClient) -> None:
    """POST to non-existent project returns HTTP 404."""
    r = _create_task(seeded_client, 99999)
    assert r.status_code == 404


# ---------------------------------------------------------------------------
# Task PATCH — column moves and partial updates (T071)
# ---------------------------------------------------------------------------

def _get_first_task_id(client: TestClient) -> int:
    project_id = _first_project_id(client)
    tasks = client.get(f"/api/v1/projects/{project_id}/tasks").json()
    return int(tasks[0]["id"])


def test_patch_task_column_move(seeded_client: TestClient) -> None:
    """PATCH with valid column returns HTTP 200 with updated column."""
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "in_progress"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 200
    assert r.json()["column"] == "in_progress"


def test_patch_task_move_to_done(seeded_client: TestClient) -> None:
    """PATCH column=done from any column is allowed (FR-006 — no restrictions)."""
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "done"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 200
    assert r.json()["column"] == "done"


def test_patch_task_backward_move(seeded_client: TestClient) -> None:
    """PATCH column=todo from done is allowed (backward movement, FR-006)."""
    task_id = _get_first_task_id(seeded_client)
    # First move to done
    seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "done"},
        headers={"X-User-Id": "1"},
    )
    # Then move back to todo
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "todo"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 200
    assert r.json()["column"] == "todo"


def test_patch_task_update_title(seeded_client: TestClient) -> None:
    """PATCH with title updates the task title."""
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"title": "Renamed Task"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 200
    assert r.json()["title"] == "Renamed Task"


def test_patch_task_empty_body_422(seeded_client: TestClient) -> None:
    """PATCH with empty body {} returns HTTP 422 (at least one field required)."""
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 422


def test_patch_task_not_found_404(seeded_client: TestClient) -> None:
    """PATCH non-existent task returns HTTP 404."""
    r = seeded_client.patch(
        "/api/v1/tasks/99999",
        json={"column": "done"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 404


def test_patch_task_missing_user_id_401(seeded_client: TestClient) -> None:
    """PATCH without X-User-Id returns HTTP 401."""
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "in_progress"},
    )
    assert r.status_code == 401


def test_patch_response_excludes_comments(seeded_client: TestClient) -> None:
    """PATCH response is TaskResponse (no comments field)."""
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "in_review"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 200
    assert "comments" not in r.json()


def test_patch_task_invalid_column_422(seeded_client: TestClient) -> None:
    """PATCH with an invalid column value returns HTTP 422 (US3-AC1 / CHK013).

    # US3-AC1 — error path: column enum must be one of todo|in_progress|in_review|done
    """
    task_id = _get_first_task_id(seeded_client)
    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": "backlog"},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 422


def test_patch_task_same_column_no_change(seeded_client: TestClient) -> None:
    """PATCH to the task's current column returns HTTP 200 with column unchanged (US3-AC3).

    # US3-AC3 — move to current column produces no visible change and no error
    """
    task_id = _get_first_task_id(seeded_client)
    # Determine the current column via a GET before patching
    project_id = _first_project_id(seeded_client)
    tasks = seeded_client.get(f"/api/v1/projects/{project_id}/tasks").json()
    current_column = next(t["column"] for t in tasks if t["id"] == task_id)

    r = seeded_client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"column": current_column},
        headers={"X-User-Id": "1"},
    )
    assert r.status_code == 200
    assert r.json()["column"] == current_column
