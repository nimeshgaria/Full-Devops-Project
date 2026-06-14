import pytest
import json
from app.main import app


@pytest.fixture
def client():
    """Create a test client — Flask's built-in test helper."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoints:
    def test_health_returns_200(self, client):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_healthy_status(self, client):
        response = client.get("/health")

        data = response.get_json()

        assert response.status_code == 200
        assert data["status"] == "healthy"

    def test_ready_returns_200(self, client):
        response = client.get("/ready")
        assert response.status_code == 200


class TestHomeEndpoint:
    def test_home_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_home_contains_message(self, client):
        data = json.loads(client.get("/").data)
        assert "message" in data
        assert data["status"] == "running"


class TestItemsEndpoints:
    def test_get_all_items(self, client):
        response = client.get("/items")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "items" in data
        assert data["count"] == 3

    def test_get_existing_item(self, client):
        response = client.get("/items/1")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["id"] == 1
        assert data["name"] == "Laptop"

    def test_get_nonexistent_item_returns_404(self, client):
        response = client.get("/items/999")
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "error" in data

    def test_simulate_error_returns_500(self, client):
        response = client.get("/simulate-error")
        assert response.status_code == 500
