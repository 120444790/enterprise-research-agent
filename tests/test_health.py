from fastapi.testclient import TestClient

import app.main as main_module

from tests.fakes import FakeDatabase, FakeRedis

def test_health_endpoints(monkeypatch):

    fake_database = FakeDatabase()
    fake_redis = FakeRedis()

    monkeypatch.setattr(
        main_module,
        "create_database",
        lambda settings: fake_database,
    )

    monkeypatch.setattr(
        main_module,
        "create_redis",
        lambda settings: fake_redis,
    )

    app = main_module.create_app()

    with TestClient(app) as client:

        live_response = client.get(
            "/api/v1/health/live"
        )

        ready_response = client.get(
            "/api/v1/health/ready"
        )

        assert live_response.status_code == 200
        assert live_response.json()["status"] == "alive"

        assert ready_response.status_code == 200
        assert ready_response.json()["status"] == "ready"

    assert fake_database.disposed is True
    assert fake_redis.closed is True
