"""Tests for custom industry validation, persistence, AI agent prompts, orchestration, and PDF export."""

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.models.project import Project
from app.orchestration.runner import execute_orchestration_sync
from app.prompts.architecture import build_architecture_messages
from app.prompts.ceo import build_ceo_messages
from app.prompts.finance import build_finance_messages
from app.prompts.market import build_market_messages
from app.prompts.marketing import build_marketing_messages
from app.prompts.product import build_product_messages
from app.reports.pdf_generator import generate_project_pdf
from tests.test_multi_currency import _make_currency_blueprint_mocks
from tests.test_pdf_export import make_complete_agent_outputs


def test_predefined_industry_persists_cleanly(client: TestClient, registered_user) -> None:
    """Predefined industry selection continues working identically."""
    res = client.post(
        "/projects",
        json={
            "name": "FinTech Copilot",
            "startup_idea": "Automated treasury management for SaaS teams.",
            "industry": "FinTech",
            "budget": 25000,
            "budget_currency": "USD",
        },
        headers=registered_user["headers"],
    )
    assert res.status_code == 201, res.text
    assert res.json()["industry"] == "FinTech"


def test_custom_industry_creates_persists_and_survives_refresh(
    client: TestClient, db_session, registered_user
) -> None:
    """Custom industry 'Real Estate / PropTech' persists cleanly and displays instead of 'Other'."""
    res = client.post(
        "/projects",
        json={
            "name": "PropFlow AI",
            "startup_idea": "Automated lease underwriting and tenant triage for property managers.",
            "industry": "Real Estate / PropTech",
            "budget": 1000000,
            "budget_currency": "INR",
        },
        headers=registered_user["headers"],
    )
    assert res.status_code == 201, res.text
    created = res.json()
    assert created["industry"] == "Real Estate / PropTech"

    # Simulate page refresh: re-query DB and fetch both GET /projects/{id} and GET /projects
    db_session.expire_all()
    db_row = db_session.query(Project).filter(Project.id == created["id"]).first()
    assert db_row is not None
    assert db_row.industry == "Real Estate / PropTech"

    detail = client.get(f"/projects/{created['id']}", headers=registered_user["headers"])
    assert detail.status_code == 200
    assert detail.json()["industry"] == "Real Estate / PropTech"

    listing = client.get("/projects", headers=registered_user["headers"])
    assert listing.status_code == 200
    found = next(p for p in listing.json() if p["id"] == created["id"])
    assert found["industry"] == "Real Estate / PropTech"


def test_other_with_custom_industry_field_resolves_to_custom_value(
    client: TestClient, registered_user
) -> None:
    """API payload sending industry='Other' with custom_industry resolves cleanly."""
    res = client.post(
        "/projects",
        json={
            "name": "FoodChain IQ",
            "startup_idea": "Cold-chain spoilage forecasting for cloud kitchens.",
            "industry": "Other",
            "custom_industry": "  FoodTech  ",
            "budget": 50000,
            "budget_currency": "EUR",
        },
        headers=registered_user["headers"],
    )
    assert res.status_code == 201, res.text
    assert res.json()["industry"] == "FoodTech"


@pytest.mark.parametrize(
    "payload_override",
    [
        {"industry": "Other"},
        {"industry": "other"},
        {"industry": "Other", "custom_industry": ""},
        {"industry": "Other", "custom_industry": "   "},
        {"industry": "Other", "custom_industry": "Other"},
        {"industry": ""},
        {"industry": "   "},
        {"industry": "A"},
        {"industry": "X" * 101},
    ],
)
def test_invalid_or_missing_custom_industry_rejected(
    client: TestClient, registered_user, payload_override: dict
) -> None:
    """Submitting 'Other' without a valid custom industry, blank, or invalid bounds returns 422."""
    payload = {
        "name": "Invalid Industry Venture",
        "startup_idea": "Testing custom industry validation.",
        "budget": 25000,
        "budget_currency": "USD",
        **payload_override,
    }
    res = client.post("/projects", json=payload, headers=registered_user["headers"])
    assert res.status_code == 422, f"Expected 422 for {payload_override!r}, got {res.status_code}"


def test_all_six_ai_agent_prompts_receive_custom_industry() -> None:
    """All 6 specialist AI agent prompt builders embed the exact custom industry."""
    project_info = {
        "name": "PropFlow AI",
        "startup_idea": "AI lease underwriting and predictive building maintenance.",
        "industry": "Real Estate / PropTech",
        "target_audience": "Commercial Property Managers",
        "platform": "Web Application (SaaS)",
        "budget": "50000",
        "budget_amount": 50000.0,
        "budget_currency": "EUR",
    }

    for builder in [
        build_ceo_messages,
        build_market_messages,
        build_product_messages,
        build_architecture_messages,
        build_marketing_messages,
        build_finance_messages,
    ]:
        messages = builder(project_info)
        assert "Real Estate / PropTech" in messages[1].content


def test_orchestration_and_pdf_export_include_custom_industry(
    client: TestClient, isolated_db, registered_user
) -> None:
    """Orchestration passes custom industry to all 6 agents and PDF export renders it cleanly."""
    SessionLocal, _ = isolated_db
    db = SessionLocal()
    proj = Project(
        id="proj-custom-proptech",
        name="PropFlow AI",
        startup_idea="AI lease underwriting for residential portfolios.",
        industry="Real Estate / PropTech",
        target_audience="Property Managers",
        platform="Web Application (SaaS)",
        budget="1000000",
        budget_amount=1000000.0,
        budget_currency="INR",
        execution_status="Ready",
        agent_outputs={},
        user_id=registered_user["user"]["id"],
    )
    db.add(proj)
    db.commit()
    db.close()

    mock_outputs = _make_currency_blueprint_mocks("₹", "INR")
    captured_prompts: list[str] = []

    def fake_with_structured_output(schema):
        runner = MagicMock()

        def fake_invoke(messages):
            captured_prompts.append(messages[1].content)
            return mock_outputs[schema]

        runner.invoke.side_effect = fake_invoke
        return runner

    mock_client = MagicMock()
    mock_client.with_structured_output.side_effect = fake_with_structured_output

    final_state = execute_orchestration_sync("proj-custom-proptech", SessionLocal, client=mock_client)
    assert final_state["execution_status"] == "completed"
    assert len(captured_prompts) == 6
    for prompt in captured_prompts:
        assert "Real Estate / PropTech" in prompt

    # Verify PDF export for custom industry project (including _orchestration metadata)
    pdf_bytes = generate_project_pdf(
        {
            "id": "proj-custom-proptech",
            "name": "PropFlow AI",
            "startup_idea": "AI lease underwriting for residential portfolios.",
            "industry": "Real Estate / PropTech",
            "target_audience": "Property Managers",
            "platform": "Web Application (SaaS)",
            "budget": "1000000",
            "budget_amount": 1000000.0,
            "budget_currency": "INR",
            "agent_outputs": {
                **make_complete_agent_outputs(),
                "_orchestration": {"status": "completed", "progress": 100},
            },
        }
    )
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert b"%%EOF" in pdf_bytes
    assert len(pdf_bytes) > 5000
