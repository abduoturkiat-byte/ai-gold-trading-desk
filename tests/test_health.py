from datetime import datetime, timezone

from tests._requires import requires_api

pytestmark = requires_api


def test_health_ok(client):
    from app.meta import APP_VERSION

    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"status", "version", "database", "timestamp", "environment"}
    assert body["status"] == "ok"
    assert body["version"] == APP_VERSION
    assert body["database"] == "connected"
    assert body["environment"] == "testing"
    stamp = datetime.fromisoformat(body["timestamp"].replace("Z", "+00:00"))
    assert stamp.tzinfo is not None
    assert abs((datetime.now(timezone.utc) - stamp).total_seconds()) < 60


def test_health_does_not_expose_configuration(client, settings):
    text = client.get("/health").text
    assert settings.database_url not in text
    assert "sqlite:" not in text
    assert "test.db" not in text


def test_health_reports_degraded_with_503_when_database_is_down(client, monkeypatch):
    monkeypatch.setattr("app.api.health.check_connection", lambda engine: False)
    response = client.get("/health")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database"] == "unavailable"
