import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Setiap test mendapatkan database baru; data pengguna asli tidak disentuh.
    monkeypatch.setattr(config, "DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(config, "SECRET_KEY", "kunci-khusus-testing-tidak-untuk-deployment-123456")
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def register_user(client):
    def register(username="budi"):
        data = {"username": username, "password": "BelajarAPI123!"}
        response = client.post("/auth/register", json=data)
        assert response.status_code == 201
        login = client.post("/auth/login", json=data)
        assert login.status_code == 200
        return {"Authorization": "Bearer " + login.json()["access_token"]}

    return register
