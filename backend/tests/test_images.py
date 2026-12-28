import pytest

from app import images

from test_api import PROJECT

PNG = b"\x89PNG\r\n\x1a\n" + b"dados"


def upload(client, data=PNG):
    return client.post("/images", content=data)


def test_only_admin_uploads(client):
    assert upload(client).status_code == 401


def test_upload_and_serve(admin):
    path = upload(admin).json()["image_url"]
    response = admin.get(path)
    assert response.content == PNG
    assert response.headers["content-type"] == "image/png"
    assert admin.post("/projects", json={**PROJECT, "image_url": path}).json()["image_url"] == path


@pytest.mark.parametrize("data", [b"", b"<svg onload=alert(1)>", b"<html>"])
def test_rejects_other_files(admin, data):
    assert upload(admin, data).status_code == 415


def test_rejects_large_files(admin):
    assert upload(admin, PNG + b"0" * images.MAX_BYTES).status_code == 413


def test_file_removed_only_when_unused(admin):
    path = upload(admin, PNG + b"partilhada").json()["image_url"]
    body = {**PROJECT, "image_url": path}
    a, b = (admin.post("/projects", json=body).json()["id"] for _ in range(2))
    admin.put(f"/projects/{a}", json=body)
    admin.put(f"/projects/{a}", json={**body, "image_url": None})
    assert admin.get(path).status_code == 200
    admin.delete(f"/projects/{b}")
    assert admin.get(path).status_code == 404


@pytest.mark.parametrize("path", ["/images/../app.db", "/images/x.png", "/etc/passwd"])
def test_rejects_invalid_image_paths(admin, path):
    assert admin.post("/projects", json={**PROJECT, "image_url": path}).status_code == 422
