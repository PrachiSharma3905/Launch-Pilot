"""Tests verifying the three new multi-currency sample demo projects and idempotent seeding."""

from fastapi.testclient import TestClient

from app.core.budget import format_budget_display
from app.db.seed import seed_initial_projects
from app.models.project import Project
from app.prompts.architecture import build_architecture_messages
from app.prompts.ceo import build_ceo_messages
from app.prompts.finance import build_finance_messages
from app.prompts.market import build_market_messages
from app.prompts.marketing import build_marketing_messages
from app.prompts.product import build_product_messages
from app.reports.pdf_generator import generate_project_pdf
from tests.test_pdf_export import make_complete_agent_outputs


EXPECTED_NEW_DEMOS = [
    {
        "id": "proj-demo-mediconnect-301",
        "name": "MediConnect – AI Healthcare Companion",
        "industry": "HealthTech",
        "platform": "Web Application (SaaS)",
        "target_audience": "Patients, clinics, independent healthcare professionals",
        "budget": "£8,000–£20,000",
        "budget_currency": "GBP",
        "min_amount": 8000.0,
        "max_amount": 20000.0,
    },
    {
        "id": "proj-demo-cropsense-302",
        "name": "CropSense – AI Smart Farming Assistant",
        "industry": "AgriTech",
        "platform": "Web Application + Mobile Application",
        "target_audience": "Small and medium-scale farmers, agricultural consultants",
        "budget": "₹25,00,000–₹50,00,000",
        "budget_currency": "INR",
        "min_amount": 2500000.0,
        "max_amount": 5000000.0,
    },
    {
        "id": "proj-demo-tripmate-303",
        "name": "TripMate AI – Intelligent Travel Planner",
        "industry": "TravelTech",
        "platform": "Web Application (SaaS)",
        "target_audience": "Solo travelers, families, students, travel enthusiasts",
        "budget": "€10,000–€25,000",
        "budget_currency": "EUR",
        "min_amount": 10000.0,
        "max_amount": 25000.0,
    },
]


def test_seed_adds_three_new_demos_idempotently_without_touching_existing(
    client: TestClient, db_session, registered_user
) -> None:
    """Seeding preserves existing projects (e.g. PropWise), adds 3 new Ready demos, and never duplicates."""
    existing_propwise = Project(
        id="proj-propwise-existing",
        name="PropWise – AI Real Estate Assistant",
        startup_idea="Existing user venture that must remain completely untouched.",
        industry="Real Estate / PropTech",
        target_audience="Property managers",
        platform="Web Application (SaaS)",
        budget="50000",
        budget_amount=50000.0,
        budget_currency="INR",
        execution_status="completed",
        agent_outputs=make_complete_agent_outputs(),
        user_id=registered_user["user"]["id"],
    )
    db_session.add(existing_propwise)
    db_session.commit()

    # Run seeding twice to confirm strict idempotency
    seed_initial_projects(db_session)
    seed_initial_projects(db_session)

    # PropWise remains completely intact
    propwise = db_session.query(Project).filter(Project.id == "proj-propwise-existing").first()
    assert propwise is not None
    assert propwise.name == "PropWise – AI Real Estate Assistant"
    assert propwise.industry == "Real Estate / PropTech"
    assert propwise.budget == "50000"
    assert propwise.budget_amount == 50000.0
    assert propwise.budget_currency == "INR"
    assert propwise.execution_status == "completed"

    # All 3 new demos exist exactly once with exact metadata and NO fabricated agent outputs
    all_projects = db_session.query(Project).all()
    assert len(all_projects) == 7  # PropWise + 3 original demos + 3 new demos

    res = client.get("/projects", headers=registered_user["headers"])
    assert res.status_code == 200
    listed_by_id = {p["id"]: p for p in res.json()}

    for spec in EXPECTED_NEW_DEMOS:
        matches = db_session.query(Project).filter(Project.id == spec["id"]).all()
        assert len(matches) == 1
        row = matches[0]

        assert row.name == spec["name"]
        assert row.industry == spec["industry"]
        assert row.platform == spec["platform"]
        assert row.target_audience == spec["target_audience"]
        assert row.budget == spec["budget"]
        assert row.budget_currency == spec["budget_currency"]
        assert row.budget_amount is not None
        assert spec["min_amount"] <= row.budget_amount <= spec["max_amount"]
        assert row.execution_status == "Ready"
        assert row.agent_outputs == {}

        # API list + detail endpoints expose each project properly
        assert spec["id"] in listed_by_id
        detail = client.get(f"/projects/{spec['id']}", headers=registered_user["headers"])
        assert detail.status_code == 200
        d = detail.json()
        assert d["isDemo"] is True
        assert d["budgetCurrency"] == spec["budget_currency"]
        assert d["budget"] == spec["budget"]
        assert format_budget_display(d["budget"], d["budgetAmount"], d["budgetCurrency"]) == spec["budget"]


def test_new_sample_demos_pass_currency_and_industry_to_all_six_agents(db_session) -> None:
    """All 6 AI agents receive the exact currency, range, and industry for each new sample project."""
    seed_initial_projects(db_session)

    for spec in EXPECTED_NEW_DEMOS:
        project = db_session.query(Project).filter(Project.id == spec["id"]).first()
        assert project is not None
        project_info = project.to_dict()

        for builder in [
            build_ceo_messages,
            build_market_messages,
            build_product_messages,
            build_architecture_messages,
            build_marketing_messages,
            build_finance_messages,
        ]:
            messages = builder(project_info)
            prompt_text = messages[1].content
            assert f"SELECTED CURRENCY: {spec['budget_currency']}" in prompt_text
            assert spec["budget"] in prompt_text
            assert spec["industry"] in prompt_text

        # Export PDF succeeds cleanly when completed outputs are present and renders native currency range
        pdf_payload = {
            **project_info,
            "agent_outputs": {
                **make_complete_agent_outputs(),
                "_orchestration": {"status": "completed", "progress": 100},
            },
        }
        pdf_bytes = generate_project_pdf(pdf_payload)
        assert pdf_bytes.startswith(b"%PDF-1.4")
        assert b"%%EOF" in pdf_bytes
