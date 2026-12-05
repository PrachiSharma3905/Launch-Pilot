"""Comprehensive automated verification of the database and API integration phase."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from app.models.project import Project


# 1. GET /health returns HTTP 200
def test_01_get_health_returns_200(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


# 2. POST /projects creates a project successfully
def test_02_post_projects_creates_successfully(client: TestClient, registered_user) -> None:
    payload = {
        "name": "NeuroFlow Diagnostics",
        "startup_idea": "AI EEG spectral signal classifier for acute pediatric concussion assessment.",
        "industry": "HealthTech",
        "target_audience": "Pediatric emergency room physicians",
        "platform": "Medical Device Software",
        "budget": "$50,000 - $250,000 (Seed Funded)",
    }
    res = client.post("/projects", json=payload, headers=registered_user["headers"])
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "NeuroFlow Diagnostics"
    assert data["industry"] == "HealthTech"


# 3. The created project receives a valid ID
def test_03_created_project_receives_valid_id(client: TestClient, registered_user) -> None:
    payload = {
        "name": "IDValidation Corp",
        "startup_idea": "Simple startup for testing unique ID assignment.",
        "industry": "B2B SaaS",
    }
    res = client.post("/projects", json=payload, headers=registered_user["headers"])
    assert res.status_code == 201
    data = res.json()
    assert "id" in data
    assert isinstance(data["id"], str)
    assert len(data["id"]) > 5
    assert data["id"].startswith("proj-")


# 4. The created project contains all expected fields
def test_04_created_project_contains_all_expected_fields(client: TestClient, registered_user) -> None:
    payload = {
        "name": "FullSpectrum Security",
        "startup_idea": "Automated cloud IAM least-privilege role synthesizer.",
        "industry": "AI & Developer Tools",
        "target_audience": "Enterprise DevSecOps engineers",
        "platform": "CLI & Web Dashboard",
        "budget": "$100,000+",
    }
    res = client.post("/projects", json=payload, headers=registered_user["headers"])
    assert res.status_code == 201
    data = res.json()

    # Verify all expected model and response attributes exist
    expected_fields = [
        "id",
        "name",
        "title",
        "startup_idea",
        "idea",
        "industry",
        "target_audience",
        "targetAudience",
        "platform",
        "budget",
        "created_at",
        "createdAt",
        "execution_status",
        "status",
        "agent_outputs",
        "blueprint",
        "user_id",
        "userId",
    ]
    for field in expected_fields:
        assert field in data, f"Missing expected field '{field}' in response"
    assert data["user_id"] == registered_user["user"]["id"]


# 5. GET /projects returns saved projects
def test_05_get_projects_returns_saved_projects(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    # Post two projects
    p1 = {"name": "Alpha Project", "startup_idea": "Alpha idea for listing test."}
    p2 = {"name": "Beta Project", "startup_idea": "Beta idea for listing test."}
    client.post("/projects", json=p1, headers=headers)
    client.post("/projects", json=p2, headers=headers)

    res = client.get("/projects", headers=headers)
    assert res.status_code == 200
    items = res.json()
    assert isinstance(items, list)
    names = [item["name"] for item in items]
    assert "Alpha Project" in names
    assert "Beta Project" in names


# 6. GET /projects/{id} returns the correct project
def test_06_get_project_by_id_returns_correct_project(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    p = {"name": "Target Venture", "startup_idea": "Specific idea to retrieve by ID."}
    create_res = client.post("/projects", json=p, headers=headers)
    assert create_res.status_code == 201
    created_id = create_res.json()["id"]

    res = client.get(f"/projects/{created_id}", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == created_id
    assert data["name"] == "Target Venture"
    assert data["startup_idea"] == p["startup_idea"]


# 7. GET /projects/{id} returns HTTP 404 for a nonexistent project
def test_07_get_project_returns_404_for_nonexistent(client: TestClient, registered_user) -> None:
    res = client.get("/projects/nonexistent-uuid-99999", headers=registered_user["headers"])
    assert res.status_code == 404
    assert "not found" in res.json().get("detail", "").lower()


# 8. DELETE /projects/{id} deletes the requested project
def test_08_delete_project_deletes_requested(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    p = {"name": "ToDelete Venture", "startup_idea": "Idea that will be deleted."}
    create_res = client.post("/projects", json=p, headers=headers)
    proj_id = create_res.json()["id"]

    del_res = client.delete(f"/projects/{proj_id}", headers=headers)
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "deleted"
    assert del_res.json()["id"] == proj_id


# 9. Retrieving a deleted project returns HTTP 404
def test_09_retrieving_deleted_project_returns_404(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    p = {"name": "Ephemeral Venture", "startup_idea": "Short-lived idea."}
    create_res = client.post("/projects", json=p, headers=headers)
    proj_id = create_res.json()["id"]

    client.delete(f"/projects/{proj_id}", headers=headers)

    # Confirm it cannot be retrieved
    get_res = client.get(f"/projects/{proj_id}", headers=headers)
    assert get_res.status_code == 404


# 10. Invalid input returns an appropriate validation error
def test_10_invalid_input_returns_validation_error(client: TestClient, registered_user) -> None:
    # Send non-dict or invalid type
    res = client.post("/projects", json="not a json object", headers=registered_user["headers"])
    assert res.status_code == 422


# 11. Missing required fields are rejected
def test_11_missing_required_fields_rejected(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    # Both startup_idea and idea are missing
    res1 = client.post("/projects", json={"name": "No Idea Name"}, headers=headers)
    assert res1.status_code == 422

    # Empty string idea
    res2 = client.post(
        "/projects",
        json={"name": "Empty Idea Name", "startup_idea": "   "},
        headers=headers,
    )
    assert res2.status_code == 422


# 12. Agent outputs and execution status are persisted correctly
def test_12_agent_outputs_and_status_persisted(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    custom_outputs = {
        "ceo": {"summary": "Custom CEO strategy", "okrs": ["10k MRR"]},
        "finance": {"runway": "18 months"},
    }
    payload = {
        "name": "CustomAgent Venture",
        "startup_idea": "Venture with pre-computed custom agent outputs.",
        "execution_status": "Completed",
        "agent_outputs": custom_outputs,
    }
    create_res = client.post("/projects", json=payload, headers=headers)
    assert create_res.status_code == 201
    proj_id = create_res.json()["id"]

    # Retrieve and verify
    get_res = client.get(f"/projects/{proj_id}", headers=headers)
    assert get_res.status_code == 200
    data = get_res.json()
    assert data["execution_status"] == "Completed"
    assert data["status"] == "Completed"
    assert data["agent_outputs"]["ceo"]["summary"] == "Custom CEO strategy"
    assert data["agent_outputs"]["finance"]["runway"] == "18 months"


# 13. Projects remain available after database session is closed and new session is opened
def test_13_projects_persist_across_separate_sessions(
    isolated_db: tuple[sessionmaker, str],
) -> None:
    TestingSessionLocal, _ = isolated_db

    # Session 1: Create and commit
    session1: Session = TestingSessionLocal()
    new_proj = Project(
        id="proj-session-test-01",
        name="Session Persistence Test",
        startup_idea="Testing persistence across distinct SQLAlchemy sessions.",
        industry="FinTech",
        execution_status="Ready",
        agent_outputs={"ceo": {"test": "persisted"}},
    )
    session1.add(new_proj)
    session1.commit()
    session1.close()  # explicitly close session 1

    # Session 2: Open completely separate session and verify data persists in SQLite file
    session2: Session = TestingSessionLocal()
    retrieved = session2.query(Project).filter(Project.id == "proj-session-test-01").first()
    assert retrieved is not None
    assert retrieved.name == "Session Persistence Test"
    assert retrieved.industry == "FinTech"
    assert retrieved.agent_outputs["ceo"]["test"] == "persisted"
    session2.close()


# 14. The API does not return fabricated success responses
def test_14_api_does_not_return_fabricated_success(client: TestClient, registered_user) -> None:
    headers = registered_user["headers"]
    # 1. Fake GET request must strictly return 404, not fabricated 200
    bogus_id = "proj-totally-fabricated-id-999"
    get_res = client.get(f"/projects/{bogus_id}", headers=headers)
    assert get_res.status_code == 404
    assert bogus_id not in str(get_res.json().get("name", ""))

    # 2. Fake DELETE request must strictly return 404, not fabricated 200
    del_res = client.delete(f"/projects/{bogus_id}", headers=headers)
    assert del_res.status_code == 404

    # 3. When listing projects, returned objects must strictly match what was saved
    list_res = client.get("/projects", headers=headers)
    assert list_res.status_code == 200
    for proj in list_res.json():
        # Every item in the list must be retrievable individually with exact matching ID
        verify_res = client.get(f"/projects/{proj['id']}", headers=headers)
        assert verify_res.status_code == 200
        assert verify_res.json()["name"] == proj["name"]


# 15. Database errors are handled appropriately
def test_15_database_errors_handled_appropriately(client: TestClient, registered_user) -> None:
    # Raise during filter construction inside list_projects (after auth succeeds)
    with patch(
        "app.api.projects.or_",
        side_effect=OperationalError("disk I/O error", None, None),
    ):
        res = client.get("/projects", headers=registered_user["headers"])
        assert res.status_code == 500
        assert "database" in res.json().get("detail", "").lower()


@pytest.mark.parametrize(
    "raw_budget,expected_str,expected_amount",
    [
        (5000, "5000", 5000.0),
        (25000, "25000", 25000.0),
        (75500.5, "75500.5", 75500.5),
        ("$5,000", "5000", 5000.0),
        ("$500,000", "500000", 500000.0),
    ],
)
def test_16_custom_numeric_budget_persists_cleanly(
    client: TestClient,
    registered_user,
    raw_budget,
    expected_str: str,
    expected_amount: float,
) -> None:
    payload = {
        "name": "Custom Budget Venture",
        "startup_idea": "Testing custom numeric budget persistence.",
        "budget": raw_budget,
    }
    res = client.post("/projects", json=payload, headers=registered_user["headers"])
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["budget"] == expected_str
    assert data["budget_amount"] == expected_amount
    assert data["budgetAmount"] == expected_amount

    fetched = client.get(f"/projects/{data['id']}", headers=registered_user["headers"])
    assert fetched.status_code == 200
    assert fetched.json()["budget"] == expected_str
    assert fetched.json()["budget_amount"] == expected_amount


@pytest.mark.parametrize("bad_budget", [0, -100, "$0", "$-500", "   "])
def test_17_invalid_non_positive_budget_rejected(
    client: TestClient,
    registered_user,
    bad_budget,
) -> None:
    res = client.post(
        "/projects",
        json={
            "name": "Invalid Budget Venture",
            "startup_idea": "Should reject zero or negative budget.",
            "budget": bad_budget,
        },
        headers=registered_user["headers"],
    )
    assert res.status_code == 422
