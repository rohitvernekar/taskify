"""Tests for GET /health."""
from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    """Health endpoint returns HTTP 200 with status and db fields."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["db"] in ("ok", "error")  # db may be unreachable in isolated test


def test_health_db_ok_when_connected(client: TestClient) -> None:
    """When the test DB is reachable, db field returns 'ok'."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["db"] == "ok"
