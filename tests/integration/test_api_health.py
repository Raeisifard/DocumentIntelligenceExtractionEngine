from fastapi.testclient import TestClient

from diee.api.main import create_app
from diee.config.settings import Settings


def test_health_and_capabilities(tmp_path) -> None:
    settings = Settings(data_dir=tmp_path, environment="test")
    app = create_app(settings)

    with TestClient(app) as client:
        health = client.get("/api/v1/health")
        capabilities = client.get("/api/v1/capabilities")

    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert capabilities.status_code == 200
    assert capabilities.json()["status"] == "foundation_only"
