from tests._requires import requires_api

pytestmark = requires_api


def test_system_info(client):
    response = client.get("/api/v1/system/info")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {
        "project_name",
        "current_phase",
        "architecture_version",
        "enabled_modules",
        "database_type",
    }
    assert body["project_name"] == "AI Gold Trading Desk"
    assert body["current_phase"].startswith("Phase 0")
    assert body["architecture_version"] == "V1.0"
    assert body["enabled_modules"] == ["api", "config", "database", "logging", "status_page"]
    assert body["database_type"] == "sqlite"


def test_system_info_does_not_expose_configuration(client, settings):
    text = client.get("/api/v1/system/info").text
    assert settings.database_url not in text
    assert "test.db" not in text


def test_no_trading_or_ai_modules_are_enabled(client):
    modules = client.get("/api/v1/system/info").json()["enabled_modules"]
    assert not {"agents", "strategies", "execution", "trading"} & set(modules)
