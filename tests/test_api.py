from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from app import config
from app.database import connect_db
from app.main import app
from app.security import password_hasher


def test_public_endpoints(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    assert "/tasks/{task_id}" in client.get("/openapi.json").json()["paths"]


def test_registration_hides_password_and_stores_hash(client):
    response = client.post("/auth/register", json={"username": "Budi", "password": "BelajarAPI123!"})
    assert response.status_code == 201
    assert response.json()["username"] == "budi"
    assert set(response.json()) == {"id", "username", "created_at"}
    with connect_db() as db:
        saved = db.execute("SELECT password_hash FROM users").fetchone()["password_hash"]
    assert saved.startswith("$argon2id$")
    assert password_hasher.verify("BelajarAPI123!", saved)


def test_duplicate_username_and_database_still_usable(client, register_user):
    headers = register_user()
    duplicate = client.post("/auth/register", json={"username": "BUDI", "password": "PasswordLain123!"})
    assert duplicate.status_code == 409
    assert client.get("/auth/me", headers=headers).json()["username"] == "budi"
    assert client.post("/tasks", headers=headers, json={"title": "Setelah konflik"}).status_code == 201


@pytest.mark.parametrize("username,password", [("budi", "salah"), ("tidak_ada", "salah"), ("' OR 1=1 --", "salah")])
def test_bad_login(client, register_user, username, password):
    register_user()
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 401
    assert response.json()["detail"] == "Username atau password salah."


def test_task_lifecycle(client, register_user):
    headers = register_user()
    created = client.post("/tasks", headers=headers, json={"title": "  Belajar API  ", "description": "Baca panduan"})
    assert created.status_code == 201
    task = created.json()
    task_url = f"/tasks/{task['id']}"
    assert task["title"] == "Belajar API"
    assert task["completed"] is False
    assert "user_id" not in task
    assert client.get(task_url, headers=headers).json() == task
    assert client.get("/tasks", headers=headers).json() == [task]
    changed = client.patch(task_url, headers=headers, json={"completed": True}).json()
    assert changed["completed"] is True
    assert changed["title"] == task["title"]
    assert changed["created_at"] == task["created_at"]
    assert changed["updated_at"] >= task["updated_at"]
    edited = client.patch(task_url, headers=headers, json={"title": "Selesai belajar", "description": ""})
    assert edited.status_code == 200
    assert edited.json()["description"] == ""
    deleted = client.delete(task_url, headers=headers)
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(task_url, headers=headers).status_code == 404


def test_users_cannot_access_each_others_tasks(client, register_user):
    budi = register_user("budi")
    siti = register_user("siti")
    task = client.post("/tasks", headers=budi, json={"title": "Rahasia Budi"}).json()
    url = f"/tasks/{task['id']}"
    assert client.get("/tasks", headers=siti).json() == []
    assert client.get(url, headers=siti).status_code == 404
    assert client.patch(url, headers=siti, json={"title": "Diambil Siti"}).status_code == 404
    assert client.delete(url, headers=siti).status_code == 404
    assert client.get(url, headers=budi).json()["title"] == "Rahasia Budi"


@pytest.mark.parametrize("method,url,body", [
    ("GET", "/auth/me", None), ("GET", "/tasks", None),
    ("POST", "/tasks", {"title": "Baru"}), ("GET", "/tasks/1", None),
    ("PATCH", "/tasks/1", {"completed": True}), ("DELETE", "/tasks/1", None),
])
def test_private_routes_need_token(client, method, url, body):
    response = client.request(method, url, json=body)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("kind", ["expired", "wrong_signature", "missing_exp", "invalid_sub", "unknown_user", "invalid_text"])
def test_invalid_tokens(client, register_user, kind):
    register_user()
    payload = {"sub": "1", "iat": datetime.now(timezone.utc), "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    key = config.SECRET_KEY
    if kind == "expired":
        payload["exp"] = datetime.now(timezone.utc) - timedelta(seconds=1)
    elif kind == "wrong_signature":
        key = "kunci-lain-yang-panjangnya-lebih-dari-32-karakter"
    elif kind == "missing_exp":
        del payload["exp"]
    elif kind == "invalid_sub":
        payload["sub"] = "bukan-angka"
    elif kind == "unknown_user":
        payload["sub"] = "99999"
    token = jwt.encode(payload, key, algorithm="HS256") if kind != "invalid_text" else "bukan-token"
    assert client.get("/tasks", headers={"Authorization": f"Bearer {token}"}).status_code == 401


@pytest.mark.parametrize("body", [
    {"title": ""}, {"title": "   "}, {"title": "a" * 151},
    {"title": "Valid", "description": "a" * 1001},
    {"title": "Valid", "user_id": 999}, {"title": None},
])
def test_invalid_task_input(client, register_user, body):
    headers = register_user()
    assert client.post("/tasks", headers=headers, json=body).status_code == 422
    assert client.get("/tasks", headers=headers).json() == []


@pytest.mark.parametrize("body", [{}, {"title": "  "}, {"completed": None}, {"completed": "false"}, {"user_id": 99}])
def test_invalid_update_keeps_original_task(client, register_user, body):
    headers = register_user()
    task = client.post("/tasks", headers=headers, json={"title": "Asli"}).json()
    url = f"/tasks/{task['id']}"
    assert client.patch(url, headers=headers, json=body).status_code == 422
    assert client.get(url, headers=headers).json() == task


@pytest.mark.parametrize("body", [
    {"username": "ab", "password": "password123"},
    {"username": "budi", "password": "123"},
    {"username": "budi", "password": "a" * 129},
    {"username": "' OR 1=1 --", "password": "password123"},
    {"username": "budi", "password": "password123", "is_admin": True},
])
def test_invalid_registration(client, body):
    assert client.post("/auth/register", json=body).status_code == 422


def test_filters_and_pagination(client, register_user):
    headers = register_user()
    tasks = [client.post("/tasks", headers=headers, json={"title": title}).json() for title in ["Pertama", "Kedua", "Ketiga"]]
    client.patch(f"/tasks/{tasks[0]['id']}", headers=headers, json={"completed": True})
    assert len(client.get("/tasks?completed=true", headers=headers).json()) == 1
    assert len(client.get("/tasks?completed=false", headers=headers).json()) == 2
    page = client.get("/tasks?limit=1&offset=1", headers=headers).json()
    assert page[0]["id"] == tasks[1]["id"]
    assert client.get("/tasks?offset=99", headers=headers).json() == []
    for query in ["limit=0", "limit=101", "offset=-1", "completed=asal"]:
        assert client.get("/tasks?" + query, headers=headers).status_code == 422


def test_sql_injection_text_is_only_data(client, register_user):
    headers = register_user()
    title = "'); DROP TABLE users; --"
    response = client.post("/tasks", headers=headers, json={"title": title})
    assert response.status_code == 201
    assert response.json()["title"] == title
    assert client.get("/auth/me", headers=headers).status_code == 200


def test_data_survives_application_restart(client, register_user):
    headers = register_user()
    created = client.post("/tasks", headers=headers, json={"title": "Tetap tersimpan"}).json()
    # Startup dijalankan lagi dengan database file yang sama.
    with TestClient(app) as second_client:
        assert second_client.get(f"/tasks/{created['id']}", headers=headers).json() == created


def test_missing_task_returns_404(client, register_user):
    headers = register_user()
    assert client.get("/tasks/99999", headers=headers).status_code == 404
    assert client.patch("/tasks/99999", headers=headers, json={"completed": True}).status_code == 404
    assert client.delete("/tasks/99999", headers=headers).status_code == 404


def test_startup_rejects_missing_secret(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SECRET_KEY", "")
    monkeypatch.setattr(config, "DATABASE_PATH", str(tmp_path / "not-created.db"))
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        with TestClient(app):
            pass
    assert not (tmp_path / "not-created.db").exists()
