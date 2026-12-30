"""Tests for comment endpoints (Phase 6 coverage)."""
import pytest
from fastapi.testclient import TestClient


def _get_a_task_id(seeded_client: TestClient) -> int:
    """Helper: return the ID of the first task in the first seeded project."""
    projects = seeded_client.get("/api/v1/projects").json()
    project_id = projects[0]["id"]
    tasks = seeded_client.get(f"/api/v1/projects/{project_id}/tasks").json()
    return int(tasks[0]["id"])


def test_create_comment(seeded_client: TestClient) -> None:
    """POST creates a comment and returns 201 with CommentResponse."""
    task_id = _get_a_task_id(seeded_client)
    response = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Great work!"},
        headers={"X-User-Id": "2"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["body"] == "Great work!"
    assert data["author"]["id"] == 2
    assert data["is_edited"] is False


def test_create_comment_whitespace_body_rejected(seeded_client: TestClient) -> None:
    """POST with whitespace-only body returns 422."""
    task_id = _get_a_task_id(seeded_client)
    response = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "   "},
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 422


def test_create_comment_empty_body_rejected(seeded_client: TestClient) -> None:
    """POST with empty body returns 422."""
    task_id = _get_a_task_id(seeded_client)
    response = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": ""},
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 422


def test_create_comment_body_too_long(seeded_client: TestClient) -> None:
    """POST with body > 2000 chars returns 422."""
    task_id = _get_a_task_id(seeded_client)
    response = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "a" * 2001},
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 422


def test_create_comment_missing_auth(seeded_client: TestClient) -> None:
    """POST without X-User-Id returns 401."""
    task_id = _get_a_task_id(seeded_client)
    response = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Hello"},
    )
    assert response.status_code == 401


def test_patch_comment_updates_body(seeded_client: TestClient) -> None:
    """PATCH updates comment body and sets is_edited=True."""
    task_id = _get_a_task_id(seeded_client)
    created = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Original text"},
        headers={"X-User-Id": "2"},
    ).json()
    comment_id = created["id"]

    response = seeded_client.patch(
        f"/api/v1/comments/{comment_id}",
        json={"body": "Updated text"},
        headers={"X-User-Id": "3"},  # any user may edit
    )
    assert response.status_code == 200
    data = response.json()
    assert data["body"] == "Updated text"
    assert data["is_edited"] is True
    assert data["author"]["id"] == 2  # original author preserved


def test_patch_comment_whitespace_rejected(seeded_client: TestClient) -> None:
    """PATCH with whitespace body returns 422."""
    task_id = _get_a_task_id(seeded_client)
    created = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Some text"},
        headers={"X-User-Id": "1"},
    ).json()
    response = seeded_client.patch(
        f"/api/v1/comments/{created['id']}",
        json={"body": "  "},
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 422


def test_delete_comment(seeded_client: TestClient) -> None:
    """DELETE returns 204 and removes the comment."""
    task_id = _get_a_task_id(seeded_client)
    created = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "To be deleted"},
        headers={"X-User-Id": "1"},
    ).json()
    comment_id = created["id"]

    response = seeded_client.delete(
        f"/api/v1/comments/{comment_id}",
        headers={"X-User-Id": "2"},
    )
    assert response.status_code == 204


def test_delete_comment_twice_returns_404(seeded_client: TestClient) -> None:
    """Second DELETE on same comment returns 404."""
    task_id = _get_a_task_id(seeded_client)
    created = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Delete me twice"},
        headers={"X-User-Id": "1"},
    ).json()
    comment_id = created["id"]
    seeded_client.delete(f"/api/v1/comments/{comment_id}", headers={"X-User-Id": "1"})
    response = seeded_client.delete(
        f"/api/v1/comments/{comment_id}",
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 404


def test_list_comments_ascending_order(seeded_client: TestClient) -> None:
    """GET comments returns comments in created_at ascending order."""
    task_id = _get_a_task_id(seeded_client)
    for body in ["First comment", "Second comment", "Third comment"]:
        seeded_client.post(
            f"/api/v1/tasks/{task_id}/comments",
            json={"body": body},
            headers={"X-User-Id": "1"},
        )
    response = seeded_client.get(f"/api/v1/tasks/{task_id}/comments")
    assert response.status_code == 200
    comments = response.json()
    # Verify created_at is non-decreasing
    for i in range(1, len(comments)):
        assert comments[i]["created_at"] >= comments[i - 1]["created_at"]


def test_create_comment_task_not_found_404(seeded_client: TestClient) -> None:
    """POST to a non-existent task returns HTTP 404 (US4-AC1 / CHK027-adjacent).

    # US4-AC1 — 404 error path: task must exist before a comment can be created
    # contracts §POST /tasks/{task_id}/comments: Response 404 if task not found
    """
    response = seeded_client.post(
        "/api/v1/tasks/99999/comments",
        json={"body": "This task does not exist"},
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 404


def test_list_comments_task_not_found_404(seeded_client: TestClient) -> None:
    """GET comments on a non-existent task returns HTTP 404 (US4-AC2 / CHK027).

    # US4-AC2 — 404 error path: task must exist to list its comments
    # contracts §GET /tasks/{task_id}/comments: Response 404 if task not found
    """
    response = seeded_client.get("/api/v1/tasks/99999/comments")
    assert response.status_code == 404


def test_patch_comment_not_found_404(seeded_client: TestClient) -> None:
    """PATCH a non-existent comment returns HTTP 404 (FR-008a / CHK026).

    # FR-008a — 404 error path: comment must exist to be edited
    # contracts §PATCH /comments/{comment_id}: Response 404 if comment not found
    """
    response = seeded_client.patch(
        "/api/v1/comments/99999",
        json={"body": "Updated text"},
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 404


def test_patch_comment_missing_auth_401(seeded_client: TestClient) -> None:
    """PATCH comment without X-User-Id returns HTTP 401 (FR-008a / CHK029).

    # FR-008a — 401 error path: X-User-Id required on all write endpoints
    # contracts §Authentication: write endpoints require valid X-User-Id header
    """
    task_id = _get_a_task_id(seeded_client)
    created = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "Auth test comment"},
        headers={"X-User-Id": "1"},
    ).json()
    response = seeded_client.patch(
        f"/api/v1/comments/{created['id']}",
        json={"body": "Should be rejected"},
    )
    assert response.status_code == 401


def test_delete_comment_missing_auth_401(seeded_client: TestClient) -> None:
    """DELETE comment without X-User-Id returns HTTP 401 (FR-008b / CHK025).

    # FR-008b — 401 error path: X-User-Id required on all write endpoints
    # contracts §Authentication: write endpoints require valid X-User-Id header
    """
    task_id = _get_a_task_id(seeded_client)
    created = seeded_client.post(
        f"/api/v1/tasks/{task_id}/comments",
        json={"body": "To be not-deleted due to missing auth"},
        headers={"X-User-Id": "2"},
    ).json()
    response = seeded_client.delete(f"/api/v1/comments/{created['id']}")
    assert response.status_code == 401
