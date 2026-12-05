"""Pytest configuration and isolated database fixtures."""

import os
import tempfile
import uuid
from collections.abc import Generator
from typing import Any
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.session import Base, get_db
from app.main import create_app


@pytest.fixture(scope="function")
def isolated_db() -> Generator[tuple[sessionmaker, str], None, None]:
    """Create an isolated, temporary SQLite database file for each test.
    Guarantees the actual development database (launchpilot.db) is never touched.
    """
    tmp_file = tempfile.NamedTemporaryFile(suffix="_test.db", delete=False)
    tmp_path = tmp_file.name
    tmp_file.close()

    db_url = f"sqlite:///{tmp_path}"
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False},
        echo=False,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Ensure models are loaded and create clean schema
    import app.models.project  # noqa: F401
    import app.models.user  # noqa: F401

    Base.metadata.create_all(bind=engine)

    yield TestingSessionLocal, tmp_path

    # Clean up test database
    engine.dispose()
    if os.path.exists(tmp_path):
        try:
            os.remove(tmp_path)
        except OSError:
            pass


@pytest.fixture(scope="function")
def db_session(isolated_db: tuple[sessionmaker, str]) -> Generator[Session, None, None]:
    """Database session bound to the isolated temporary SQLite database."""
    TestingSessionLocal, _ = isolated_db
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(isolated_db: tuple[sessionmaker, str]) -> Generator[TestClient, None, None]:
    """Test client bound to an isolated temporary SQLite database."""
    TestingSessionLocal, _ = isolated_db
    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with patch("app.api.projects.SessionLocal", TestingSessionLocal):
        with TestClient(app) as test_client:
            yield test_client

    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def registered_user(client: TestClient) -> dict[str, Any]:
    """Register a unique user and return user payload, token, and auth headers."""
    email = f"user-{uuid.uuid4().hex[:10]}@example.com"
    res = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "SecurePass123",
        },
    )
    assert res.status_code == 201, res.text
    data = res.json()
    return {
        "user": data["user"],
        "token": data["access_token"],
        "headers": {"Authorization": f"Bearer {data['access_token']}"},
        "email": email,
        "password": "SecurePass123",
    }


@pytest.fixture(scope="function")
def second_user(client: TestClient) -> dict[str, Any]:
    """Register a second distinct user for ownership isolation tests."""
    email = f"other-{uuid.uuid4().hex[:10]}@example.com"
    res = client.post(
        "/auth/register",
        json={
            "name": "Other User",
            "email": email,
            "password": "OtherPass123",
        },
    )
    assert res.status_code == 201, res.text
    data = res.json()
    return {
        "user": data["user"],
        "token": data["access_token"],
        "headers": {"Authorization": f"Bearer {data['access_token']}"},
        "email": email,
        "password": "OtherPass123",
    }
