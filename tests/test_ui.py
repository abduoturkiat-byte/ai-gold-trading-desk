"""Read-only status page. Requires fastapi, httpx and sqlalchemy."""

from tests._requires import requires_api

pytestmark = requires_api


def test_status_page_is_served_as_html_with_security_headers(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "AI Gold Trading Desk" in response.text
    csp = response.headers["content-security-policy"]
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp
    assert response.headers["x-content-type-options"] == "nosniff"


def test_status_page_assets_are_served(client):
    script = client.get("/ui/app.js")
    style = client.get("/ui/style.css")
    assert script.status_code == 200
    assert style.status_code == 200
    # The page reads exactly these two endpoints and nothing else.
    assert "/health" in script.text
    assert "/api/v1/system/info" in script.text


def test_status_page_does_not_expose_configuration(client, settings):
    for path in ("/", "/ui/app.js", "/ui/style.css"):
        text = client.get(path).text
        assert settings.database_url not in text
        assert "test.db" not in text


def test_status_page_is_not_listed_in_openapi(client):
    paths = set(client.get("/openapi.json").json()["paths"])
    assert "/" not in paths
    assert not any(path.startswith("/ui") for path in paths)


def test_status_page_is_available_in_production_too(tmp_path):
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app

    cfg = Settings(environment="production", database_url=f"sqlite:///{tmp_path / 'p.db'}")
    with TestClient(create_app(cfg)) as production_client:
        assert production_client.get("/").status_code == 200
