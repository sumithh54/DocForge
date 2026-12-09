"""Tests for the /health endpoint."""
from app.config import REDIS_QUEUE_NAME


def test_health_check_healthy(client, test_redis):
    """Health endpoint should return 200 when Redis is reachable."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["redis_connected"] is True
    assert data["queue"] == REDIS_QUEUE_NAME
    assert data["queue_length"] == 0


def test_health_check_returns_503_when_redis_down(client, test_redis, monkeypatch):
    """Health endpoint should return 503 when Redis is unreachable."""
    import app.main as main

    original_ping = main.redis_conn.ping

    def broken_ping():
        raise ConnectionError("Redis is down")

    monkeypatch.setattr(main.redis_conn, "ping", broken_ping)

    response = client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "unhealthy"
    assert data["redis_connected"] is False

    # Restore
    monkeypatch.setattr(main.redis_conn, "ping", original_ping)
