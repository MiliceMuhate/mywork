import time

import pytest

from app import auth

PROJECT = {
    "title": "Loja", "description": "Uma loja.", "stack": ["React", "FastAPI"],
    "live_url": "https://loja.example.com/", "github_url": "https://github.com/x/loja", "image_url": None,
}


def test_public_can_list_but_not_write(client):
    assert client.get("/projects").json() == []
    assert client.post("/projects", json=PROJECT).status_code == 401
    assert client.put("/projects/1", json=PROJECT).status_code == 401
    assert client.delete("/projects/1").status_code == 401


def test_admin_crud_newest_first(admin):
    first = admin.post("/projects", json=PROJECT)
    assert first.status_code == 201
    second = admin.post("/projects", json={**PROJECT, "title": "Blog"}).json()
    assert [p["title"] for p in admin.get("/projects").json()] == ["Blog", "Loja"]
    url = f"/projects/{second['id']}"
    assert admin.put(url, json={**PROJECT, "title": "Blog 2"}).json()["title"] == "Blog 2"
    assert admin.delete(url).status_code == 204
    assert admin.delete(url).status_code == 404
    assert [p["title"] for p in admin.get("/projects").json()] == ["Loja"]


@pytest.mark.parametrize("change", [
    {"live_url": "javascript:alert(1)"}, {"github_url": ""}, {"title": "  "}, {"image_url": "data:text/html,x"},
])
def test_rejects_invalid_projects(admin, change):
    assert admin.post("/projects", json={**PROJECT, **change}).status_code == 422


def test_login_blocks_after_five_failures(client):
    for _ in range(5):
        assert client.post("/login", json={"password": "errada"}).status_code == 401
    assert client.post("/login", json={"password": "password-de-teste"}).status_code == 429


def test_login_limit_ignores_forged_forwarded_for(client):
    for i in range(5):
        client.post("/login", json={"password": "errada"}, headers={"X-Real-IP": "9.9.9.9", "X-Forwarded-For": f"1.1.1.{i}"})
    good = {"password": "password-de-teste"}
    assert client.post("/login", json=good, headers={"X-Real-IP": "9.9.9.9", "X-Forwarded-For": "1.1.1.9"}).status_code == 429
    assert client.post("/login", json=good, headers={"X-Real-IP": "8.8.8.8"}).status_code == 204


def test_logout(admin):
    assert admin.get("/session").json() == {"admin": True}
    admin.post("/logout")
    assert admin.get("/session").json() == {"admin": False}


def test_rejects_forged_and_expired_tokens():
    past = str(int(time.time()) - 1)
    future = str(int(time.time()) + 999)
    assert auth.is_valid(auth.create_token())
    for token in [None, "", "abc", "é.é", f"{future}.{'0' * 64}", f"{past}.{auth._sign(past)}"]:
        assert not auth.is_valid(token)
