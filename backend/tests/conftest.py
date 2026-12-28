import os
import tempfile

os.environ.update(
    ADMIN_PASSWORD="password-de-teste", SECRET_KEY="x" * 32,
    DATABASE_URL="sqlite:///:memory:", APP_URL="http://localhost",
    DATA_DIR=tempfile.mkdtemp(),
)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import auth
from app.db import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)

    def db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = db
    auth._failures.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def admin(client):
    assert client.post("/login", json={"password": "password-de-teste"}).status_code == 204
    return client
