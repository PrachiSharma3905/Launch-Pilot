"""Automated tests for user registration, login, JWT auth, and project ownership."""

from fastapi.testclient import TestClient

from app.models.project import Project


def test_register_creates_user_and_returns_token(client: TestClient) -> None:
    res = client.post(
        "/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "Analytical123",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "ada@example.com"
    assert data["user"]["name"] == "Ada Lovelace"
    assert "password" not in data["user"]
    assert "hashed_password" not in data["user"]


def test_register_rejects_duplicate_email(client: TestClient, registered_user) -> None:
    res = client.post(
        "/auth/register",
        json={
            "name": "Duplicate",
            "email": registered_user["email"],
            "password": "AnotherPass123",
        },
    )
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"].lower()


def test_register_rejects_weak_password(client: TestClient) -> None:
    res = client.post(
        "/auth/register",
        json={"name": "Weak", "email": "weak@example.com", "password": "short"},
    )
    assert res.status_code == 422


def test_login_returns_token_for_valid_credentials(client: TestClient, registered_user) -> None:
    res = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["access_token"]
    assert data["user"]["email"] == registered_user["email"]


def test_login_rejects_invalid_password(client: TestClient, registered_user) -> None:
    res = client.post(
        "/auth/login",
        json={"email": registered_user["email"], "password": "WrongPassword99"},
    )
    assert res.status_code == 401
    assert "incorrect" in res.json()["detail"].lower()


def test_login_rejects_unknown_email(client: TestClient) -> None:
    res = client.post(
        "/auth/login",
        json={"email": "missing@example.com", "password": "Whatever123"},
    )
    assert res.status_code == 401


def test_me_returns_current_user(client: TestClient, registered_user) -> None:
    res = client.get("/auth/me", headers=registered_user["headers"])
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == registered_user["user"]["id"]
    assert data["email"] == registered_user["email"]


def test_me_rejects_missing_token(client: TestClient) -> None:
    res = client.get("/auth/me")
    assert res.status_code == 401


def test_me_rejects_invalid_token(client: TestClient) -> None:
    res = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert res.status_code == 401


def test_logout_requires_auth_and_succeeds(client: TestClient, registered_user) -> None:
    res = client.post("/auth/logout", headers=registered_user["headers"])
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_projects_require_authentication(client: TestClient) -> None:
    assert client.get("/projects").status_code == 401
    assert client.post("/projects", json={"name": "X", "startup_idea": "Y idea"}).status_code == 401


def test_user_only_sees_own_projects_plus_demos(
    client: TestClient,
    db_session,
    registered_user,
    second_user,
) -> None:
    # Seed a shared demo project
    demo = Project(
        id="proj-fleetai-991",
        name="EcoFleet Intelligence",
        startup_idea="Demo fleet idea.",
        industry="Climate & CleanTech",
        execution_status="completed",
        agent_outputs={},
        user_id=None,
    )
    # Private project belonging to second user
    other_proj = Project(
        id="proj-other-private",
        name="Other Private Venture",
        startup_idea="Should not be visible to first user.",
        industry="FinTech",
        execution_status="Ready",
        agent_outputs={},
        user_id=second_user["user"]["id"],
    )
    db_session.add_all([demo, other_proj])
    db_session.commit()

    # First user creates their own project
    create_res = client.post(
        "/projects",
        headers=registered_user["headers"],
        json={"name": "Mine Only", "startup_idea": "Private idea for ownership test."},
    )
    assert create_res.status_code == 201
    mine_id = create_res.json()["id"]

    list_res = client.get("/projects", headers=registered_user["headers"])
    assert list_res.status_code == 200
    ids = {p["id"] for p in list_res.json()}
    assert mine_id in ids
    assert "proj-fleetai-991" in ids
    assert "proj-other-private" not in ids


def test_cannot_access_another_users_private_project(
    client: TestClient,
    db_session,
    registered_user,
    second_user,
) -> None:
    private = Project(
        id="proj-secret-owner",
        name="Secret Venture",
        startup_idea="Hidden from other accounts.",
        industry="B2B SaaS",
        execution_status="Ready",
        agent_outputs={},
        user_id=second_user["user"]["id"],
    )
    db_session.add(private)
    db_session.commit()

    headers = registered_user["headers"]
    assert client.get("/projects/proj-secret-owner", headers=headers).status_code == 404
    assert client.delete("/projects/proj-secret-owner", headers=headers).status_code == 404
    assert client.post("/projects/proj-secret-owner/run", headers=headers).status_code == 404


def test_demo_projects_are_read_only(
    client: TestClient,
    db_session,
    registered_user,
) -> None:
    demo = Project(
        id="proj-medscribe-102",
        name="MedScribe Ambient Copilot",
        startup_idea="Demo medical scribe.",
        industry="HealthTech",
        execution_status="completed",
        agent_outputs={},
        user_id=None,
    )
    db_session.add(demo)
    db_session.commit()

    headers = registered_user["headers"]
    get_res = client.get("/projects/proj-medscribe-102", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["isDemo"] is True

    del_res = client.delete("/projects/proj-medscribe-102", headers=headers)
    assert del_res.status_code == 403
    assert "read-only" in del_res.json()["detail"].lower()

    run_res = client.post("/projects/proj-medscribe-102/run", headers=headers)
    assert run_res.status_code == 403


def test_created_project_is_owned_by_current_user(client: TestClient, registered_user) -> None:
    res = client.post(
        "/projects",
        headers=registered_user["headers"],
        json={
            "name": "Owned Venture",
            "startup_idea": "Should be tagged with the authenticated user id.",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["user_id"] == registered_user["user"]["id"]
    assert data["userId"] == registered_user["user"]["id"]
    assert data["is_demo"] is False


def test_auth_via_api_prefix(client: TestClient) -> None:
    res = client.post(
        "/api/auth/register",
        json={
            "name": "API Prefix User",
            "email": "apiprefix@example.com",
            "password": "ApiPrefix123",
        },
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "apiprefix@example.com"


def test_register_rejects_password_over_72_bytes(client: TestClient) -> None:
    res = client.post(
        "/auth/register",
        json={
            "name": "Long Password User",
            "email": "longpw@example.com",
            "password": "a" * 73,
        },
    )
    assert res.status_code == 422


def test_jwt_uses_configured_algorithm(monkeypatch) -> None:
    from app.config import get_settings
    from app.core.security import create_access_token, decode_access_token
    import jwt as pyjwt

    monkeypatch.setenv("JWT_ALGORITHM", "HS512")
    get_settings.cache_clear()
    try:
        token = create_access_token(subject="user-alg-test")
        header = pyjwt.get_unverified_header(token)
        assert header["alg"] == "HS512"
        decoded = decode_access_token(token)
        assert decoded["sub"] == "user-alg-test"
    finally:
        monkeypatch.delenv("JWT_ALGORITHM", raising=False)
        get_settings.cache_clear()


def test_unassigned_legacy_projects_not_exposed_to_users(
    client: TestClient,
    db_session,
    registered_user,
) -> None:
    legacy = Project(
        id="proj-legacy-unowned",
        name="Legacy Orphaned Venture",
        startup_idea="Unassigned legacy project.",
        industry="B2B SaaS",
        execution_status="completed",
        agent_outputs={},
        user_id=None,
    )
    db_session.add(legacy)
    db_session.commit()

    list_res = client.get("/projects", headers=registered_user["headers"])
    assert list_res.status_code == 200
    assert "proj-legacy-unowned" not in {p["id"] for p in list_res.json()}

    get_res = client.get("/projects/proj-legacy-unowned", headers=registered_user["headers"])
    assert get_res.status_code == 404
