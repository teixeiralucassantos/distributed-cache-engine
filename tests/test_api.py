from fastapi.testclient import TestClient

from cache_engine.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_set_and_get_key():
    client.put("/cache/nome", json={"value": "Maria"})
    response = client.get("/cache/nome")
    assert response.status_code == 200
    assert response.json() == {"key": "nome", "value": "Maria"}


def test_get_missing_key_returns_404():
    response = client.get("/cache/nao-existe")
    assert response.status_code == 404


def test_stats_endpoint_reports_counts():
    client.put("/cache/x", json={"value": 1})
    client.get("/cache/x")
    stats = client.get("/stats").json()
    assert stats["hits"] >= 1
    assert "hit_rate" in stats
