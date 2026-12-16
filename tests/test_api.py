
from fastapi.testclient import TestClient
from backend.app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_resource_status_endpoint():
    response = client.get("/api/v1/resource-status")

    assert response.status_code == 200

    data = response.json()

    assert "cpu_percent" in data
    assert "memory" in data


def test_cache_status_endpoint():
    response = client.get("/api/v1/cache/status")

    assert response.status_code == 200
    assert "entries" in response.json()


def test_database_status_endpoint():
    response = client.get("/api/v1/database/status")

    assert response.status_code == 200
    assert "search_history_entries" in response.json()


def test_route_endpoint():
    response = client.post(
        "/api/v1/route",
        json={
            "query": "Hi NEXORA"
        }
    )

    assert response.status_code == 200
    assert response.json()["strategy"] in [
        "fast",
        "local_ai",
        "lightweight"
    ]


def test_empty_route_query():
    response = client.post(
        "/api/v1/route",
        json={
            "query": "   "
        }
    )

    assert response.status_code == 400


def test_empty_search_query():
    response = client.post(
        "/api/v1/knowledge/search",
        json={
            "query": "   ",
            "top_k": 5
        }
    )

    assert response.status_code == 400
