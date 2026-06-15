from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from core.config import settings
from db.session import get_session
from main import app
from models.user import User
from utils.helpers import hash_password


TEST_DB_PATH = Path("test.db")

engine = create_engine(
    settings.TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    SQLModel.metadata.create_all(engine)

    yield

    SQLModel.metadata.drop_all(engine)

    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture
def session():
    with Session(engine) as session:
        yield session

        for table in reversed(SQLModel.metadata.sorted_tables):
            session.exec(table.delete())

        session.commit()


@pytest.fixture
def client(session):
    def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def api_prefix():
    return settings.API_V1_STR


@pytest.fixture
def test_user(session):
    user = User(
        username="testuser",
        email="user@example.com",
        password=hash_password("string"),
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    return user


@pytest.fixture
def auth_headers(client, api_prefix, test_user):
    response = client.post(
        f"{api_prefix}/auth/login",
        json={
            "email": "user@example.com",
            "password": "string",
        },
    )

    assert response.status_code == 200, response.json()

    token = response.json()["data"]["access_token"]

    return {"Authorization": f"Bearer {token}"}
