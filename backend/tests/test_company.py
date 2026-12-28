import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.db import Project, init_db

from test_api import PROJECT


def test_company_project_does_not_need_code(admin):
    body = {**PROJECT, "company": " Acme ", "github_url": ""}
    created = admin.post("/projects", json=body)
    assert created.status_code == 201
    assert (created.json()["company"], created.json()["github_url"]) == ("Acme", "")


@pytest.mark.parametrize("change", [
    {"github_url": ""},
    {"company": None, "github_url": ""},
    {"company": "  ", "github_url": ""},
    {"company": "Acme", "github_url": "javascript:alert(1)"},
])
def test_rejects_invalid_combinations(admin, change):
    assert admin.post("/projects", json={**PROJECT, **change}).status_code == 422


def test_existing_database_gains_company_and_keeps_projects(tmp_path):
    engine = create_engine(f"sqlite:///{(tmp_path / 'old.db').as_posix()}")
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE projects (id INTEGER NOT NULL PRIMARY KEY, title VARCHAR(80) NOT NULL, "
            "description TEXT NOT NULL, stack JSON NOT NULL, live_url TEXT NOT NULL, "
            "github_url TEXT NOT NULL, image_url TEXT, created_at DATETIME NOT NULL)"
        ))
        connection.execute(text(
            "INSERT INTO projects VALUES (1, 'antigo', 'd', '[]', 'https://a.pt/', 'https://b.pt/', NULL, '2026-12-29 00:00:00')"
        ))
    init_db(engine)
    init_db(engine)
    with Session(engine) as session:
        project = session.get(Project, 1)
        assert (project.title, project.company) == ("antigo", None)
    engine.dispose()
