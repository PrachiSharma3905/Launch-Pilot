"""Automated tests for PDF export endpoint and ReportLab blueprint generator."""

import io
import pytest
from fastapi.testclient import TestClient

from app.models.project import Project
from app.reports.pdf_generator import generate_project_pdf
from app.schemas.agent_blueprints import ConsolidatedProjectBlueprint


def make_complete_agent_outputs() -> dict:
    """Return a fully valid 6-agent dictionary conforming strictly to schemas."""
    return {
        "ceo": {
            "executiveSummary": "EcoFleet Intelligence transforms commercial electric vehicle operations.",
            "problemStatement": "Urban delivery fleets face severe peak-hour charging rate spikes and battery depletion.",
            "solutionOverview": "An autonomous fleet energy telemetry copilot orchestrating depot charging windows.",
            "valueProposition": [
                "28% reduction in fleet kWh charging expenses",
                "Zero midday battery stranding events",
                "Extend battery life by 30%",
            ],
            "strategicObjectives": [
                {"quarter": "Q1 2027", "goal": "Pilot with 5 regional operators", "kpi": "94% telemetry uptime"},
                {"quarter": "Q2 2027", "goal": "Integrate utility demand-response rebate API", "kpi": "$1,200 annual ancillary revenue"},
            ],
            "riskMitigationMatrix": [
                {"risk": "Fleet telematics API fragmentation", "severity": "High", "mitigation": "Develop hardware-agnostic ingestion pipelines."},
            ],
        },
        "market": {
            "marketSize": {
                "tam": "$28.4 Billion",
                "sam": "$6.2 Billion",
                "som": "$480 Million",
                "description": "Expanding commercial EV telematics market at 26.8% CAGR.",
            },
            "customerPersonas": [
                {
                    "name": "Marcus Vance",
                    "role": "VP of Fleet Operations",
                    "painPoints": ["Blindsided by peak utility demand charges", "Driver battery anxiety"],
                    "buyingMotivation": "Must achieve corporate net-zero targets while lowering total cost of ownership.",
                }
            ],
            "competitors": [
                {
                    "name": "Samsara EV Module",
                    "type": "Direct",
                    "strengths": "Strong brand awareness and enterprise carrier penetration",
                    "weaknesses": "Lacks deep chemistry-level battery degradation models",
                    "ourDifferentiator": "Proprietary real-time battery equity preservation algorithms",
                }
            ],
            "marketTailwinds": [
                "Municipal Clean Air mandates restricting combustion vans",
                "Adoption of ISO 15118 plug-and-charge standards",
            ],
        },
        "product": {
            "corePhilosophy": "Zero cognitive load for drivers; mathematical certainty for depot managers.",
            "mvpFeatures": [
                {"feature": "Depot Smart Charge Scheduler", "description": "Auto-sequences overnight plug-in queues", "priority": "Must Have"},
                {"feature": "Dynamic Range Predictor", "description": "Calculates real range factoring elevation and payload", "priority": "Must Have"},
                {"feature": "Utility Tariff Arbitrage Bridge", "description": "Automatically schedules top-ups during lowest rate tiers", "priority": "Should Have"},
            ],
            "v2Roadmap": [
                "V2G bidirectional power grid feedback revenue dispatch",
                "Predictive cell maintenance warnings before thermal runaway",
            ],
            "userJourney": [
                {"step": 1, "title": "Connect Telematics", "userAction": "Enters Geotab API key into settings", "systemResponse": "Auto-discovers 38 delivery vans in 15 seconds"},
                {"step": 2, "title": "Optimize Routes", "userAction": "Uploads day route manifest", "systemResponse": "Outputs charging schedules guaranteeing zero SLA breaches"},
            ],
            "designPrinciples": [
                "Sub-second telemetry render speeds",
                "High-contrast sunlight readable dashboards",
                "Zero driver distraction during transit",
            ],
        },
        "architecture": {
            "techStack": [
                {"category": "Frontend UI", "recommendation": "Next.js 16 + React 19 + Tailwind CSS", "rationale": "Server-rendered responsive logistics control rooms"},
                {"category": "Backend API", "recommendation": "FastAPI + Python 3.12 + SQLAlchemy 2", "rationale": "High-throughput asynchronous telemetry ingest"},
                {"category": "Database Layer", "recommendation": "SQLite (dev) / PostgreSQL + TimescaleDB (prod)", "rationale": "Optimized time-series battery telemetry logging"},
            ],
            "architectureSummary": "Event-driven architecture ingesting CAN-bus packets every 15 seconds into state estimators.",
            "coreServices": [
                {"service": "Telemetry Ingestion Gateway", "purpose": "Validates and parses CAN-bus telemetry packets", "protocol": "WebSockets / HTTPS"},
                {"service": "Charge Schedule Solver", "purpose": "Mixed-integer programming solver for depot charging queues", "protocol": "gRPC / Internal REST"},
            ],
            "databaseSchemaPreview": [
                {"table": "vehicles", "keyFields": ["id (PK)", "vin", "model", "capacity_kwh", "soh_pct"]},
                {"table": "telemetry_frames", "keyFields": ["id (PK)", "vehicle_id (FK)", "timestamp", "soc_pct", "battery_temp_c"]},
            ],
            "securityAndScalability": [
                "Mutual TLS (mTLS) for all external telematics gateway connections",
                "Role-Based Access Control (RBAC) separating depot dispatchers from drivers",
                "AES-256 encryption at rest for customer route manifests",
            ],
        },
        "marketing": {
            "positioningStatement": "For commercial electric fleet operators, EcoFleet is the autonomous telematics copilot that cuts energy costs by 28%.",
            "goBorderStrategy": "Bottom-up regional depot acquisition targeting fleets with 15-100 electric delivery vans.",
            "acquisitionChannels": [
                {"channel": "Fleet Electrification Expos & Summits", "strategy": "Live ROI calculator on tablet kiosks", "expectedCac": "$450", "timeframe": "Quarter 1-2"},
                {"channel": "Direct Inbound via Telematics Marketplaces", "strategy": "Listing on Geotab and Samsara app marketplaces", "expectedCac": "$180", "timeframe": "Quarter 2-4"},
            ],
            "launchMilestones": [
                {"week": "Week 1-4", "activity": "Closed beta with 3 regional delivery contractors", "deliverable": "100+ commercial vans onboarded"},
                {"week": "Week 8", "activity": "Public marketplace launch on telematics directories", "deliverable": "500 active vehicles on platform"},
            ],
            "contentGrowthLoops": [
                "Exportable monthly Verified Carbon Savings certificate shareable on LinkedIn and investor reports",
            ],
        },
        "finance": {
            "monetizationModel": "Per-vehicle monthly SaaS subscription with tiered volume pricing.",
            "pricingTiers": [
                {"tier": "Starter Fleet", "price": "$29 / vehicle / mo", "features": ["Real-time range prediction", "Standard depot queueing", "Weekly reports"], "targetAudience": "Fleets of 5-25 vehicles"},
                {"tier": "Enterprise Operations", "price": "$49 / vehicle / mo", "features": ["Full tariff arbitrage", "Utility rebate automation", "Dedicated SLA", "API access"], "targetAudience": "Fleets of 25-250 vehicles"},
            ],
            "unitEconomics": [
                {"metric": "Gross Margin", "projectedValue": "84%", "context": "Low telematics ingestion and compute overhead per vehicle frame"},
                {"metric": "Payback Period", "projectedValue": "3.1 Months", "context": "High organic referral rate among commercial logistics peers"},
                {"metric": "LTV / CAC Ratio", "projectedValue": "6.8x", "context": "Multi-year annual contracts driven by measurable utility bill savings"},
            ],
            "monthlyProjections": [
                {"month": "Month 1", "users": 150, "mrr": "$4,350", "burnRate": "$12,000"},
                {"month": "Month 6", "users": 850, "mrr": "$28,900", "burnRate": "$22,000"},
                {"month": "Month 12", "users": 2800, "mrr": "$95,200", "burnRate": "$38,000"},
            ],
            "runwayAndBreakeven": {
                "estimatedRunway": "14 Months on $250k Seed capital",
                "breakevenHorizon": "Month 7 (projected operational cash-flow positive)",
                "capitalRequirement": "$150,000 engineering and telematics certification capital",
            },
        },
    }


# ==========================================
# 1. Successful Export Tests
# ==========================================

def test_export_pdf_success_completed_project(client: TestClient, db_session, registered_user):
    """A completed project with valid 6-agent outputs returns 200 and a valid PDF."""
    proj = Project(
        id="proj-export-test-01",
        name="EcoFleet Intelligence",
        startup_idea="An AI-powered fleet routing and telemetry copilot.",
        industry="Climate & CleanTech",
        target_audience="Fleet managers",
        platform="Web Application",
        budget="$100k",
        execution_status="completed",
        agent_outputs=make_complete_agent_outputs(),
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    response = client.get(
        "/projects/proj-export-test-01/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "EcoFleet_Intelligence_Blueprint.pdf" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")
    assert len(response.content) > 5000  # Multi-page rich PDF


def test_export_pdf_via_api_prefix(client: TestClient, db_session, registered_user):
    """The /api/projects/{id}/export endpoint works identically."""
    proj = Project(
        id="proj-export-test-api",
        name="API Prefix Venture",
        startup_idea="Testing /api prefix route.",
        industry="DevOps",
        target_audience="Developers",
        platform="Web App",
        budget="$50k",
        execution_status="completed",
        agent_outputs=make_complete_agent_outputs(),
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    response = client.get(
        "/api/projects/proj-export-test-api/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


# ==========================================
# 2. Unknown Project Tests (404)
# ==========================================

def test_export_pdf_unknown_project_returns_404(client: TestClient, registered_user):
    """Requesting export for a nonexistent project returns 404 Not Found."""
    response = client.get(
        "/projects/proj-nonexistent-999/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 404
    data = response.json()
    assert "not found" in data["detail"].lower()


# ==========================================
# 3. Incomplete Execution Tests (400)
# ==========================================

@pytest.mark.parametrize("status", ["in_progress", "failed", "Ready"])
def test_export_pdf_incomplete_status_rejected_400(
    client: TestClient, db_session, registered_user, status: str
):
    """Projects whose execution status is not 'completed' are strictly rejected with 400."""
    proj = Project(
        id=f"proj-incomplete-{status}",
        name=f"Incomplete Project ({status})",
        startup_idea="Workflow in progress or failed.",
        industry="SaaS",
        target_audience="Users",
        platform="Web App",
        budget="$20k",
        execution_status=status,
        agent_outputs=make_complete_agent_outputs(),
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    response = client.get(
        f"/projects/proj-incomplete-{status}/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 400
    data = response.json()
    assert "has not completed successfully" in data["detail"]


# ==========================================
# 4. Missing Agent Output Tests (400)
# ==========================================

@pytest.mark.parametrize("missing_agent", ["ceo", "market", "product", "architecture", "marketing", "finance"])
def test_export_pdf_missing_agent_output_rejected_400(
    client: TestClient, db_session, registered_user, missing_agent: str
):
    """Completed projects missing any of the 6 required agent outputs are rejected with 400."""
    outputs = make_complete_agent_outputs()
    del outputs[missing_agent]

    proj = Project(
        id=f"proj-missing-{missing_agent}",
        name=f"Missing {missing_agent.title()} Venture",
        startup_idea="Testing missing agent output rejection.",
        industry="Fintech",
        target_audience="Traders",
        platform="Web App",
        budget="$50k",
        execution_status="completed",
        agent_outputs=outputs,
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    response = client.get(
        f"/projects/proj-missing-{missing_agent}/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 400
    data = response.json()
    assert "missing or malformed" in data["detail"].lower()


# ==========================================
# 5. Malformed Agent Output Tests (400)
# ==========================================

def test_export_pdf_malformed_agent_output_rejected_400(
    client: TestClient, db_session, registered_user
):
    """Completed projects with invalid/corrupted schema values are rejected with 400."""
    outputs = make_complete_agent_outputs()
    # Violate literal constraint: priority must be "Must Have", "Should Have", or "Nice to Have"
    outputs["product"]["mvpFeatures"][0]["priority"] = "InvalidPriority"

    proj = Project(
        id="proj-malformed-feature",
        name="Malformed Feature Venture",
        startup_idea="Testing schema validation failure.",
        industry="AI",
        target_audience="Engineers",
        platform="Web App",
        budget="$50k",
        execution_status="completed",
        agent_outputs=outputs,
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    response = client.get(
        "/projects/proj-malformed-feature/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 400
    data = response.json()
    assert "missing or malformed" in data["detail"].lower()


# ==========================================
# 6. PDF Content & Generator Direct Tests
# ==========================================

def test_pdf_generator_produces_rich_content():
    """Verify generate_project_pdf directly creates a valid multi-page PDF."""
    raw_data = {
        "id": "proj-direct-gen",
        "name": "Direct Generator Venture",
        "startup_idea": "Autonomous drone dispatching for rural clinics.",
        "industry": "Health & CleanTech",
        "target_audience": "Hospital Administrators",
        "platform": "Hardware + Cloud SaaS",
        "budget": "$100,000",
        "created_at": "2026-10-13",
        "agent_outputs": make_complete_agent_outputs(),
    }

    pdf_bytes = generate_project_pdf(raw_data)
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert len(pdf_bytes) > 8000
    # PDF footer check: NumberedCanvas outputs trailer %%EOF
    assert b"%%EOF" in pdf_bytes


def test_pdf_generator_rejects_empty_outputs():
    """generate_project_pdf raises ValidationError if agent outputs are empty."""
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        generate_project_pdf({
            "id": "proj-empty",
            "name": "Empty Venture",
            "startup_idea": "Empty idea.",
            "agent_outputs": {},
        })


# ==========================================
# 7. Regression Test: Status Inconsistency
# ==========================================

def test_regression_ready_status_inconsistency_and_completed_export(
    client: TestClient, db_session, registered_user
):
    """Regression test: projects with status 'Ready' cannot be exported as PDF until

    their outputs are genuinely validated and status is updated to 'completed'.
    Incomplete or missing agent outputs must never be marked completed or exported.
    """
    headers = registered_user["headers"]
    outputs = make_complete_agent_outputs()

    # 1. Project is initially in 'Ready' status with valid agent outputs
    proj = Project(
        id="proj-regression-skillbridge-like",
        name="SkillBridge AI Regression",
        startup_idea="AI-powered skill gap analyzer for enterprise engineering teams.",
        industry="EdTech",
        target_audience="VP of Engineering",
        platform="Web Application (SaaS)",
        budget="$50,000",
        execution_status="Ready",
        agent_outputs=outputs,
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    # 2. Verify backend accurately reports 'Ready'
    get_res = client.get("/projects/proj-regression-skillbridge-like", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["status"] == "Ready"
    assert get_res.json()["execution_status"] == "Ready"

    # 3. Export attempt fails because status is 'Ready', not 'completed'
    export_fail = client.get(
        "/projects/proj-regression-skillbridge-like/export",
        headers=headers,
    )
    assert export_fail.status_code == 400
    assert "current status: 'Ready'" in export_fail.json()["detail"]

    # 4. Verify all 6 outputs against schemas
    validated = ConsolidatedProjectBlueprint.model_validate(proj.agent_outputs)
    assert validated.ceo.executiveSummary is not None
    assert validated.finance.monetizationModel is not None

    # 5. Correct status using existing status conventions ('completed')
    proj.execution_status = "completed"
    db_session.commit()

    # 6. Retry export: now succeeds with HTTP 200 and valid PDF
    export_success = client.get(
        "/projects/proj-regression-skillbridge-like/export",
        headers=headers,
    )
    assert export_success.status_code == 200
    assert export_success.headers["content-type"] == "application/pdf"
    assert export_success.content.startswith(b"%PDF-1.4")
    assert b"%%EOF" in export_success.content
    assert len(export_success.content) > 5000

    # 7. Confirm that incomplete workflows (e.g. only 2 of 6 agents) cannot be marked completed or exported
    incomplete_outputs = {
        "ceo": outputs["ceo"],
        "market": outputs["market"],
    }
    incomplete_proj = Project(
        id="proj-regression-incomplete",
        name="Incomplete AI",
        startup_idea="Partial run only.",
        industry="EdTech",
        target_audience="VP of Engineering",
        platform="Web Application",
        budget="$10,000",
        execution_status="failed",
        agent_outputs=incomplete_outputs,
        user_id=registered_user["user"]["id"],
    )
    db_session.add(incomplete_proj)
    db_session.commit()

    incomplete_export = client.get(
        "/projects/proj-regression-incomplete/export",
        headers=headers,
    )
    assert incomplete_export.status_code == 400
    assert "has not completed successfully" in incomplete_export.json()["detail"]


def test_export_pdf_succeeds_when_orchestration_metadata_present(
    client: TestClient, db_session, registered_user
):
    """Regression test: stored _orchestration metadata must not break PDF export validation."""
    outputs = make_complete_agent_outputs()
    outputs["_orchestration"] = {
        "status": "completed",
        "current_agent": None,
        "progress": 100,
        "completed_agents": ["ceo", "market", "product", "architecture", "marketing", "finance"],
        "error": None,
        "failed_agent": None,
        "started_at": "2026-12-04T21:30:00+00:00",
        "completed_at": "2026-12-04T21:30:45+00:00",
    }

    proj = Project(
        id="proj-export-with-orch-meta",
        name="Orchestrated Venture PDF",
        startup_idea="Testing PDF export when _orchestration metadata is persisted.",
        industry="EdTech",
        target_audience="Students",
        platform="Web Application (SaaS)",
        budget="10000",
        execution_status="completed",
        agent_outputs=outputs,
        user_id=registered_user["user"]["id"],
    )
    db_session.add(proj)
    db_session.commit()

    response = client.get(
        "/projects/proj-export-with-orch-meta/export",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == "application/pdf"
    assert 'attachment; filename="Orchestrated_Venture_PDF_Blueprint.pdf"' == response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF-1.4")
    assert b"%%EOF" in response.content
    assert len(response.content) > 5000

    # Ensure persisted _orchestration metadata in DB was preserved untouched
    db_session.expire_all()
    saved = db_session.query(Project).filter(Project.id == "proj-export-with-orch-meta").first()
    assert "_orchestration" in saved.agent_outputs
    assert saved.agent_outputs["_orchestration"]["status"] == "completed"


def test_pdf_generator_still_rejects_non_internal_extra_keys():
    """Excluding _orchestration must not weaken strict extra='forbid' validation on unknown keys."""
    from pydantic import ValidationError

    outputs = make_complete_agent_outputs()
    outputs["_orchestration"] = {"status": "completed"}
    outputs["unexpected_extra"] = {"bogus": True}

    with pytest.raises(ValidationError) as exc_info:
        generate_project_pdf({
            "id": "proj-bad-extra",
            "name": "Extra Key Venture",
            "startup_idea": "Should reject unknown non-internal keys.",
            "agent_outputs": outputs,
        })
    assert "unexpected_extra" in str(exc_info.value)

