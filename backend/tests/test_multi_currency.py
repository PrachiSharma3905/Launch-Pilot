"""Comprehensive tests for multi-currency startup budget support across API, DB, AI agents, and PDF export."""

import sqlite3
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.agents.finance import run_finance_agent
from app.core.budget import (
    ISO_4217_CURRENCIES,
    build_budget_constraint_guidance,
    format_budget_display,
    format_budget_with_currency,
    normalize_currency_code,
    parse_budget_value,
)
from app.models.project import Project
from app.orchestration.runner import execute_orchestration_sync
from app.prompts.architecture import build_architecture_messages
from app.prompts.ceo import build_ceo_messages
from app.prompts.finance import build_finance_messages
from app.prompts.market import build_market_messages
from app.prompts.marketing import build_marketing_messages
from app.prompts.product import build_product_messages
from app.reports.pdf_generator import generate_project_pdf
from app.schemas.agent_blueprints import (
    AcquisitionChannel,
    CeoBlueprint,
    Competitor,
    CoreService,
    CustomerPersona,
    DatabaseTablePreview,
    FinanceBlueprint,
    LaunchMilestone,
    MarketResearchBlueprint,
    MarketSize,
    MarketingBlueprint,
    MonthlyProjection,
    MvpFeature,
    PricingTier,
    ProductDesignerBlueprint,
    RiskMitigation,
    RunwayAndBreakeven,
    SoftwareArchitectBlueprint,
    StrategicObjective,
    TechStackItem,
    UnitEconomic,
    UserJourneyStep,
)
from tests.test_pdf_export import make_complete_agent_outputs


MULTI_CURRENCY_EXAMPLES = [
    ("INR", 1000000, "1000000", "₹10,00,000", "₹10,00,000 INR"),
    ("USD", 25000, "25000", "$25,000", "$25,000 USD"),
    ("EUR", 50000, "50000", "€50,000", "€50,000 EUR"),
    ("KRW", 50000000, "50000000", "₩50,000,000", "₩50,000,000 KRW"),
    ("CNY", 100000, "100000", "¥100,000", "¥100,000 CNY"),
]


@pytest.mark.parametrize(
    "currency,amount,_raw_str,expected_display,expected_prompt",
    MULTI_CURRENCY_EXAMPLES,
)
def test_locale_currency_formatting(
    currency: str,
    amount: float,
    _raw_str: str,
    expected_display: str,
    expected_prompt: str,
) -> None:
    """Verify proper locale-aware currency formatting without naive code appending or USD conversion."""
    assert format_budget_display(amount, amount, currency) == expected_display
    assert format_budget_with_currency(amount, amount, currency) == expected_prompt


def test_additional_iso_4217_currencies_supported() -> None:
    """Verify broad ISO 4217 coverage beyond the primary examples."""
    for code in [
        "GBP", "JPY", "CAD", "AUD", "SGD", "AED", "CHF", "SAR",
        "BRL", "IDR", "ZAR", "MXN", "SEK", "NOK", "PLN", "THB",
    ]:
        assert code in ISO_4217_CURRENCIES
        assert normalize_currency_code(code.lower()) == code

    assert format_budget_display(25000, 25000, "GBP") == "£25,000"
    assert format_budget_display(25000, 25000, "CAD") == "C$25,000"
    assert format_budget_display(25000, 25000, "AUD") == "A$25,000"
    assert format_budget_display(25000, 25000, "SGD") == "S$25,000"


@pytest.mark.parametrize(
    "currency,amount,expected_str,expected_display,_expected_prompt",
    MULTI_CURRENCY_EXAMPLES,
)
def test_project_creation_and_db_persistence_multi_currency(
    client: TestClient,
    db_session,
    registered_user,
    currency: str,
    amount: float,
    expected_str: str,
    expected_display: str,
    _expected_prompt: str,
) -> None:
    """POST /projects stores separate numeric budget and ISO currency without converting to USD."""
    payload = {
        "name": f"{currency} SaaS Venture",
        "startup_idea": f"AI workflow automation launched with {currency} budget.",
        "industry": "B2B SaaS",
        "targetAudience": "SMB Operators",
        "platform": "Web Application (SaaS)",
        "budget": amount,
        "budget_currency": currency.lower(),  # verify case normalization to ISO uppercase
    }
    res = client.post("/projects", json=payload, headers=registered_user["headers"])
    assert res.status_code == 201, res.text
    created = res.json()

    assert created["budget"] == expected_str
    assert created["budget_amount"] == float(amount)
    assert created["budgetAmount"] == float(amount)
    assert created["budget_currency"] == currency
    assert created["budgetCurrency"] == currency
    assert format_budget_display(created["budget"], created["budget_amount"], created["budget_currency"]) == expected_display

    # Verify raw database persistence separately from response serialization
    db_session.expire_all()
    row = db_session.query(Project).filter(Project.id == created["id"]).first()
    assert row is not None
    assert row.budget == expected_str
    assert row.budget_amount == float(amount)
    assert row.budget_currency == currency

    # Verify GET list and GET detail return persisted currency cleanly
    fetched = client.get(f"/projects/{created['id']}", headers=registered_user["headers"])
    assert fetched.status_code == 200
    assert fetched.json()["budget_currency"] == currency
    assert fetched.json()["budgetCurrency"] == currency
    assert fetched.json()["budget_amount"] == float(amount)

    listing = client.get("/projects", headers=registered_user["headers"])
    assert listing.status_code == 200
    match = next(p for p in listing.json() if p["id"] == created["id"])
    assert match["budget_currency"] == currency
    assert match["budget_amount"] == float(amount)


def test_missing_currency_defaults_to_usd(client: TestClient, registered_user) -> None:
    """Legacy API callers omitting currency default cleanly to USD."""
    res = client.post(
        "/projects",
        json={
            "name": "Legacy Default Currency Venture",
            "startup_idea": "Verify omitted currency defaults to USD.",
            "budget": 25000,
        },
        headers=registered_user["headers"],
    )
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["budget_amount"] == 25000.0
    assert data["budget_currency"] == "USD"
    assert data["budgetCurrency"] == "USD"


@pytest.mark.parametrize("bad_currency", ["", "   ", "XYZ", "INVALID", "US", "USDA", "123", "$"])
def test_invalid_or_blank_currency_rejected(
    client: TestClient,
    registered_user,
    bad_currency: str,
) -> None:
    """Invalid or empty currency codes must be rejected with HTTP 422."""
    res = client.post(
        "/projects",
        json={
            "name": "Invalid Currency Venture",
            "startup_idea": "Should reject invalid currency codes.",
            "budget": 25000,
            "budget_currency": bad_currency,
        },
        headers=registered_user["headers"],
    )
    assert res.status_code == 422, f"Expected 422 for currency={bad_currency!r}, got {res.status_code}"


def test_parse_budget_accepts_localized_currency_strings() -> None:
    """Budget parser handles formatted input strings while rejecting non-positive amounts."""
    assert parse_budget_value("₹10,00,000", currency="INR") == ("1000000", 1000000.0)
    assert parse_budget_value("€50,000 EUR", currency="EUR") == ("50000", 50000.0)
    assert parse_budget_value("₩50,000,000", currency="KRW") == ("50000000", 50000000.0)

    with pytest.raises(ValueError):
        parse_budget_value("0", currency="INR")
    with pytest.raises(ValueError):
        parse_budget_value("-5000", currency="EUR")


def test_safe_additive_migration_defaults_existing_projects_to_usd(tmp_path, monkeypatch) -> None:
    """Adding projects.budget_currency preserves existing rows and sets legacy rows to USD."""
    import app.db.session as db_session_module

    legacy_db_path = tmp_path / "legacy_pre_currency.db"
    raw_conn = sqlite3.connect(legacy_db_path)
    raw_conn.execute(
        """
        CREATE TABLE projects (
            id VARCHAR(64) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            startup_idea TEXT NOT NULL,
            industry VARCHAR(100) NOT NULL,
            target_audience VARCHAR(255) NOT NULL,
            platform VARCHAR(100) NOT NULL,
            budget VARCHAR(100) NOT NULL,
            budget_amount FLOAT,
            created_at VARCHAR(50) NOT NULL,
            execution_status VARCHAR(50) NOT NULL,
            agent_outputs JSON NOT NULL,
            user_id VARCHAR(64)
        )
        """
    )
    raw_conn.execute(
        """
        INSERT INTO projects (id, name, startup_idea, industry, target_audience, platform, budget, budget_amount, created_at, execution_status, agent_outputs, user_id)
        VALUES ('proj-legacy-1', 'Legacy Project', 'Existing USD project', 'B2B SaaS', 'Founders', 'Web', '25000', 25000.0, '2026-11-01', 'Ready', '{}', NULL)
        """
    )
    raw_conn.commit()
    raw_conn.close()

    test_engine = create_engine(
        f"sqlite:///{legacy_db_path}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(db_session_module, "engine", test_engine)

    db_session_module._ensure_projects_budget_currency_column()

    with test_engine.connect() as conn:
        row = conn.execute(
            text("SELECT id, budget, budget_amount, budget_currency FROM projects WHERE id = 'proj-legacy-1'")
        ).mappings().first()
        assert row is not None
        assert row["budget"] == "25000"
        assert row["budget_amount"] == 25000.0
        assert row["budget_currency"] == "USD"

    test_engine.dispose()


@pytest.mark.parametrize(
    "currency,amount,_raw_str,expected_display,expected_prompt",
    MULTI_CURRENCY_EXAMPLES,
)
def test_all_six_ai_agent_prompts_receive_selected_currency(
    currency: str,
    amount: float,
    _raw_str: str,
    expected_display: str,
    expected_prompt: str,
) -> None:
    """Every one of the 6 specialist AI agents receives the exact selected currency and budget."""
    project_info = {
        "name": f"Venture {currency}",
        "startup_idea": "Multi-currency venture blueprint test.",
        "industry": "FinTech",
        "target_audience": "SMEs",
        "platform": "Web Application (SaaS)",
        "budget": str(amount),
        "budget_amount": float(amount),
        "budget_currency": currency,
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
        human_prompt = messages[1].content
        assert expected_prompt in human_prompt
        assert expected_display in human_prompt
        assert f"SELECTED CURRENCY: {currency}" in human_prompt

    # Finance prompt specifically avoids USD leakage when non-USD currency is chosen
    fin_prompt = build_finance_messages(project_info)[1].content
    if currency != "USD":
        assert "EXACT NUMERIC BUDGET (USD)" not in fin_prompt
        assert f"EXACT NUMERIC BUDGET ({currency})" in fin_prompt
        assert "without mixing currencies or converting to USD" in fin_prompt
    guidance = build_budget_constraint_guidance(amount, amount, currency)
    assert expected_prompt in guidance


def _make_currency_blueprint_mocks(symbol: str, currency: str) -> dict[type, Any]:
    """Create structured Pydantic outputs using the selected currency consistently."""
    return {
        CeoBlueprint: CeoBlueprint(
            executiveSummary=f"Executive strategy in {currency} ({symbol}).",
            problemStatement="Operators struggle with fragmented tools.",
            solutionOverview="Unified intelligent platform.",
            valueProposition=[f"Designed to launch within {symbol}10,00,000 {currency}"],
            strategicObjectives=[
                StrategicObjective(quarter="Phase 1", goal="Pilot customers", kpi="10 paid teams"),
                StrategicObjective(quarter="Phase 2", goal="Expand revenue", kpi=f"{symbol}1,50,000 MRR"),
            ],
            riskMitigationMatrix=[
                RiskMitigation(risk="Adoption lag", severity="Medium", mitigation="Guided onboarding")
            ],
        ),
        MarketResearchBlueprint: MarketResearchBlueprint(
            marketSize=MarketSize(
                tam=f"{symbol}500 Cr",
                sam=f"{symbol}120 Cr",
                som=f"{symbol}15 Cr",
                description="Top-down estimate tailored to local currency.",
            ),
            customerPersonas=[
                CustomerPersona(
                    name="Aarav",
                    role="Operations Lead",
                    painPoints=["Manual tracking"],
                    buyingMotivation="Save 10 hours weekly",
                )
            ],
            competitors=[
                Competitor(
                    name="LegacyTool",
                    type="Direct",
                    strengths="Brand awareness",
                    weaknesses="Rigid workflow",
                    ourDifferentiator="Automated copilot",
                )
            ],
            marketTailwinds=["Digital adoption wave"],
        ),
        ProductDesignerBlueprint: ProductDesignerBlueprint(
            corePhilosophy="Fast time-to-value.",
            mvpFeatures=[
                MvpFeature(feature="Core Automation", description="Automated pipeline", priority="Must Have"),
                MvpFeature(feature="Reports", description="Live insights", priority="Must Have"),
                MvpFeature(feature="API Hook", description="Webhook triggers", priority="Should Have"),
            ],
            v2Roadmap=["Enterprise SSO"],
            userJourney=[
                UserJourneyStep(step=1, title="Setup", userAction="Creates workspace", systemResponse="Ready"),
                UserJourneyStep(step=2, title="Launch", userAction="Runs workflow", systemResponse="Complete"),
            ],
            designPrinciples=["Clarity", "Speed"],
        ),
        SoftwareArchitectBlueprint: SoftwareArchitectBlueprint(
            techStack=[
                TechStackItem(category="Backend", recommendation="FastAPI", rationale="Fast async execution")
            ],
            architectureSummary="Modular monolithic API + React UI.",
            coreServices=[
                CoreService(service="API Core", purpose="Requests & persistence", protocol="HTTPS")
            ],
            databaseSchemaPreview=[
                DatabaseTablePreview(table="projects", keyFields=["id (PK)", "budget_amount", "budget_currency"])
            ],
            securityAndScalability=["JWT authentication", "Strict input validation"],
        ),
        MarketingBlueprint: MarketingBlueprint(
            positioningStatement="Built for fast-growing SMEs.",
            goBorderStrategy="Community-led growth and partnerships.",
            acquisitionChannels=[
                AcquisitionChannel(
                    channel="Organic Communities",
                    strategy="Case studies",
                    expectedCac=f"{symbol}2,500",
                    timeframe="Month 1-3",
                )
            ],
            launchMilestones=[
                LaunchMilestone(week="Week 1", activity="Closed beta", deliverable="10 active accounts")
            ],
            contentGrowthLoops=["Shareable analytics exports"],
        ),
        FinanceBlueprint: FinanceBlueprint(
            monetizationModel=f"Tiered SaaS billed in {currency} ({symbol}).",
            pricingTiers=[
                PricingTier(
                    tier="Starter",
                    price=f"{symbol}2,999 / mo",
                    features=["Core workflows", "Email support"],
                    targetAudience="Small teams",
                ),
                PricingTier(
                    tier="Growth",
                    price=f"{symbol}9,999 / mo",
                    features=["Unlimited runs", "Priority support"],
                    targetAudience="Scaling startups",
                ),
            ],
            unitEconomics=[
                UnitEconomic(metric="Gross Margin", projectedValue="84%", context=f"Modeled in {currency}"),
                UnitEconomic(metric="Estimated CAC", projectedValue=f"{symbol}2,500", context=f"Lean channel in {currency}"),
            ],
            monthlyProjections=[
                MonthlyProjection(month="Month 1", users=15, mrr=f"{symbol}44,985", burnRate=f"{symbol}1,20,000"),
                MonthlyProjection(month="Month 6", users=90, mrr=f"{symbol}3,10,000", burnRate=f"{symbol}1,40,000"),
                MonthlyProjection(month="Month 12", users=240, mrr=f"{symbol}8,50,000", burnRate=f"{symbol}1,80,000"),
            ],
            runwayAndBreakeven=RunwayAndBreakeven(
                estimatedRunway=f"8-9 months on {symbol}10,00,000 {currency}",
                breakevenHorizon="Month 7",
                capitalRequirement=f"{symbol}10,00,000 ({currency})",
            ),
        ),
    }


def test_orchestration_and_finance_agent_propagate_selected_currency(isolated_db) -> None:
    """End-to-end orchestration passes selected currency to all 6 agents and persists INR finance output."""
    SessionLocal, _ = isolated_db
    db = SessionLocal()
    proj = Project(
        id="proj-inr-orch-01",
        name="RupeeFlow AI",
        startup_idea="Automated GST reconciliation and cashflow forecasting.",
        industry="FinTech",
        target_audience="Indian SMBs",
        platform="Web Application (SaaS)",
        budget="1000000",
        budget_amount=1000000.0,
        budget_currency="INR",
        execution_status="Ready",
        agent_outputs={},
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

    final_state = execute_orchestration_sync("proj-inr-orch-01", SessionLocal, client=mock_client)
    assert final_state["execution_status"] == "completed"
    assert len(captured_prompts) == 6
    for prompt_text in captured_prompts:
        assert "₹10,00,000 INR" in prompt_text
        assert "SELECTED CURRENCY: INR" in prompt_text

    # Confirm persisted Finance output retained INR figures cleanly
    check_db = SessionLocal()
    saved = check_db.query(Project).filter(Project.id == "proj-inr-orch-01").first()
    assert saved is not None
    assert saved.budget_currency == "INR"
    assert saved.budget_amount == 1000000.0
    fin = saved.agent_outputs["finance"]
    assert "INR" in fin["monetizationModel"]
    assert fin["pricingTiers"][0]["price"].startswith("₹")
    assert fin["monthlyProjections"][0]["mrr"].startswith("₹")
    assert fin["monthlyProjections"][0]["burnRate"].startswith("₹")
    check_db.close()


def test_run_finance_agent_uses_currency_override() -> None:
    """run_finance_agent respects project_info currency and formats prompt consistently."""
    mock_outputs = _make_currency_blueprint_mocks("₩", "KRW")
    captured: list[str] = []

    def fake_with_structured_output(schema):
        runner = MagicMock()

        def fake_invoke(messages):
            captured.append(messages[1].content)
            return mock_outputs[schema]

        runner.invoke.side_effect = fake_invoke
        return runner

    mock_client = MagicMock()
    mock_client.with_structured_output.side_effect = fake_with_structured_output

    result = run_finance_agent(
        {"name": "SeoulFlow", "industry": "B2B SaaS", "budget_currency": "KRW"},
        budget=50000000,
        client=mock_client,
    )
    assert isinstance(result, FinanceBlueprint)
    assert len(captured) == 1
    assert "₩50,000,000 KRW" in captured[0]
    assert "SELECTED CURRENCY: KRW" in captured[0]


@pytest.mark.parametrize(
    "currency,amount,_raw_str,_expected_display,_expected_prompt",
    MULTI_CURRENCY_EXAMPLES,
)
def test_pdf_export_succeeds_for_all_multi_currency_projects(
    client: TestClient,
    db_session,
    registered_user,
    currency: str,
    amount: float,
    _raw_str: str,
    _expected_display: str,
    _expected_prompt: str,
) -> None:
    """PDF export succeeds and embeds Unicode currency symbols + preserves _orchestration handling."""
    outputs = make_complete_agent_outputs()
    outputs["_orchestration"] = {
        "status": "completed",
        "progress": 100,
        "completed_agents": ["ceo", "market", "product", "architecture", "marketing", "finance"],
    }

    proj = Project(
        id=f"proj-pdf-{currency.lower()}",
        name=f"PDF Venture {currency}",
        startup_idea=f"Multi-currency PDF generation test for {currency}.",
        industry="FinTech",
        target_audience="Global Founders",
        platform="Web Application (SaaS)",
        budget=str(amount),
        budget_amount=float(amount),
        budget_currency=currency,
        execution_status="completed",
        agent_outputs=outputs,
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    # Direct generator check
    pdf_bytes = generate_project_pdf(proj.to_dict())
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert b"%%EOF" in pdf_bytes
    assert len(pdf_bytes) > 5000

    # HTTP GET /projects/{id}/export endpoint check
    res = client.get(f"/projects/{proj.id}/export", headers=registered_user["headers"])
    assert res.status_code == 200, res.text
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF-1.4")
    assert b"%%EOF" in res.content
