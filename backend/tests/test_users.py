"""Tests for GET /api/v1/users."""
from fastapi.testclient import TestClient


def test_list_users_returns_five(seeded_client: TestClient) -> None:
    """Users endpoint returns exactly 5 predefined team members."""
    response = seeded_client.get("/api/v1/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 5


def test_list_users_contains_correct_names(seeded_client: TestClient) -> None:
    """Users endpoint returns all expected names."""
    response = seeded_client.get("/api/v1/users")
    names = {u["name"] for u in response.json()}
    assert names == {"Alice Chen", "Bob Kumar", "Carol Santos", "David Park", "Eva Müller"}


def test_list_users_has_correct_roles(seeded_client: TestClient) -> None:
    """Alice is product_manager; others are engineers."""
    response = seeded_client.get("/api/v1/users")
    users = {u["name"]: u["role"] for u in response.json()}
    assert users["Alice Chen"] == "product_manager"
    for name in ["Bob Kumar", "Carol Santos", "David Park", "Eva Müller"]:
        assert users[name] == "engineer"


def test_list_users_no_auth_required(client: TestClient) -> None:
    """Users endpoint does not require X-User-Id header."""
    response = client.get("/api/v1/users")
    # May return empty list if not seeded, but should not 401
    assert response.status_code == 200
