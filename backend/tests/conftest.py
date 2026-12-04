"""Pytest configuration and isolated database fixtures."""

import os
import tempfile
from collections.abc import Generator
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from fastapi.testclient import TestClient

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
    from unittest.mock import patch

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


