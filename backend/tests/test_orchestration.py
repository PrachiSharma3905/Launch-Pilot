"""Automated tests for LangGraph multi-agent orchestration, error handling, and API endpoints.

Tests:
1. Successful 6-agent sequential execution.
2. Correct execution order (CEO -> Market -> Product -> Architecture -> Marketing -> Finance).
3. Upstream context propagation between specialist agents.
4. Schema validation at each step.
5. Mid-pipeline agent failure halts execution, preserves completed outputs, and marks failed.
6. Missing API key produces safe error message and marks failed.
7. Endpoints: POST /projects/{id}/run starts execution.
8. Endpoints: Duplicate-run prevention returns HTTP 409 Conflict.
9. Endpoints: Nonexistent project ID returns HTTP 404.
10. Endpoints: GET /projects/{id}/status returns live progress and safe error details.
"""

from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.project import Project
from app.orchestration import (
    acquire_project_run,
    execute_orchestration_sync,
    is_project_running,
    release_project_run,
)
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    MarketResearchBlueprint,
    ProductDesignerBlueprint,
    SoftwareArchitectBlueprint,
    MarketingBlueprint,
    FinanceBlueprint,
)


# ==========================================
# Fixtures & Helper Builders
# ==========================================

def make_valid_ceo():
    return CeoBlueprint(
        executiveSummary="Visionary orchestrator for autonomous logistics.",
        problemStatement="Dispatch latency hurts carrier margins.",
        solutionOverview="AI ambient fleet scheduler.",
        valueProposition=["Real-time rerouting", "Zero deadhead"],
        strategicObjectives=[{"quarter": "Phase 1", "goal": "Beta with 5 fleets", "kpi": "90% retention"}],
        riskMitigationMatrix=[{"risk": "Driver adoption", "severity": "Medium", "mitigation": "Mobile app"}],
    )


def make_valid_market():
    return MarketResearchBlueprint(
        marketSize={"tam": "$30B", "sam": "$6B", "som": "$300M", "description": "US regional fleets."},
        customerPersonas=[{"name": "Fleet Owner", "role": "Owner", "painPoints": ["Fuel costs"], "buyingMotivation": "Immediate ROI"}],
        competitors=[{"name": "OldTMS", "type": "Direct", "strengths": "Scale", "weaknesses": "Slow", "ourDifferentiator": "AI real-time"}],
        marketTailwinds=["ELD mandates"],
    )


def make_valid_product():
    return ProductDesignerBlueprint(
        corePhilosophy="Two-click dispatch.",
        mvpFeatures=[{"feature": "Load Matcher", "description": "Automated route matching", "priority": "Must Have"}],
        v2Roadmap=["Autonomous spot bidding"],
        userJourney=[{"step": 1, "title": "Load Ingestion", "userAction": "Uploads PDF", "systemResponse": "Parsed"}],
        designPrinciples=["Clutter free"],
    )


def make_valid_architecture():
    return SoftwareArchitectBlueprint(
        techStack=[{"category": "Backend", "recommendation": "FastAPI", "rationale": "High throughput"}],
        architectureSummary="Microservice event queue.",
        coreServices=[{"service": "Dispatch", "purpose": "Match loads", "protocol": "gRPC"}],
        databaseSchemaPreview=[{"table": "dispatches", "keyFields": ["id", "truck_id"]}],
        securityAndScalability=["TLS 1.3"],
    )


def make_valid_marketing():
    return MarketingBlueprint(
        positioningStatement="For mid-sized carriers, FleetAI cuts deadhead miles.",
        goBorderStrategy="Direct fleet partnerships.",
        acquisitionChannels=[{"channel": "Trucking Expos", "strategy": "Live demos", "expectedCac": "$150", "timeframe": "Month 1-3"}],
        launchMilestones=[{"week": "Week 1", "activity": "Alpha", "deliverable": "100 runs"}],
        contentGrowthLoops=["Driver referrals"],
    )


def make_valid_finance():
    return FinanceBlueprint(
        monetizationModel="SaaS subscription.",
        pricingTiers=[{"tier": "Starter", "price": "$49/truck/mo", "features": ["Auto dispatch"], "targetAudience": "Small fleets"}],
        unitEconomics=[{"metric": "Gross Margin", "projectedValue": "80%", "context": "Low compute"}],
        monthlyProjections=[{"month": "Month 1", "users": 10, "mrr": "$500", "burnRate": "$2,000"}],
        runwayAndBreakeven={"estimatedRunway": "12 Months", "breakevenHorizon": "Month 6", "capitalRequirement": "$50,000"},
    )


# ==========================================
# 1. Orchestration Workflow Tests
# ==========================================

def test_successful_six_agent_execution_and_persistence(db_session):
    """Workflow executes all 6 agents sequentially, updates progress, and saves all outputs."""
    # Create test project in DB
    project = Project(
        id="proj-orch-001",
        name="Orchestrated Venture",
        startup_idea="Automated freight management.",
        industry="Logistics",
        target_audience="Fleet Managers",
        platform="Web App",
        budget="$50,000",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    call_order = []

    def mock_run_ceo(*args, **kwargs):
        call_order.append("ceo")
        return make_valid_ceo()

    def mock_run_market(*args, **kwargs):
        call_order.append("market")
        # Verify upstream context
        assert kwargs.get("ceo_context") is not None
        return make_valid_market()

    def mock_run_product(*args, **kwargs):
        call_order.append("product")
        assert kwargs.get("ceo_context") is not None
        assert kwargs.get("market_context") is not None
        return make_valid_product()

    def mock_run_arch(*args, **kwargs):
        call_order.append("architecture")
        assert kwargs.get("ceo_context") is not None
        assert kwargs.get("product_context") is not None
        return make_valid_architecture()

    def mock_run_mkt(*args, **kwargs):
        call_order.append("marketing")
        assert kwargs.get("ceo_context") is not None
        assert kwargs.get("market_context") is not None
        assert kwargs.get("product_context") is not None
        return make_valid_marketing()

    def mock_run_fin(*args, **kwargs):
        call_order.append("finance")
        assert kwargs.get("ceo_context") is not None
        assert kwargs.get("market_context") is not None
        assert kwargs.get("architecture_context") is not None
        return make_valid_finance()

    with patch("app.orchestration.graph.run_ceo_agent", side_effect=mock_run_ceo), \
         patch("app.orchestration.graph.run_market_agent", side_effect=mock_run_market), \
         patch("app.orchestration.graph.run_product_agent", side_effect=mock_run_product), \
         patch("app.orchestration.graph.run_architecture_agent", side_effect=mock_run_arch), \
         patch("app.orchestration.graph.run_marketing_agent", side_effect=mock_run_mkt), \
         patch("app.orchestration.graph.run_finance_agent", side_effect=mock_run_fin):

        def session_factory():
            return db_session

        final_state = execute_orchestration_sync("proj-orch-001", session_factory)

    # 1. Verify correct execution order
    assert call_order == ["ceo", "market", "product", "architecture", "marketing", "finance"]

    # 2. Verify state
    assert final_state["execution_status"] == "completed"
    assert final_state["progress"] == 100
    assert len(final_state["completed_agents"]) == 6
    assert final_state.get("error") is None

    # 3. Verify SQLite DB persistence
    db_session.expire_all()
    updated_proj = db_session.query(Project).filter(Project.id == "proj-orch-001").first()
    assert updated_proj.execution_status == "completed"
    outputs = updated_proj.agent_outputs
    assert "ceo" in outputs
    assert "market" in outputs
    assert "product" in outputs
    assert "architecture" in outputs
    assert "marketing" in outputs
    assert "finance" in outputs
    assert outputs["_orchestration"]["status"] == "completed"
    assert outputs["_orchestration"]["progress"] == 100


def test_agent_failure_halts_workflow_and_preserves_partial_outputs(db_session):
    """When an agent fails, the graph halts immediately, preserves completed outputs, and marks failed."""
    project = Project(
        id="proj-orch-fail",
        name="Failing Venture",
        startup_idea="Test failure halting.",
        industry="Fintech",
        target_audience="Traders",
        platform="Web App",
        budget="$10k",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    called = []

    def mock_ceo(*args, **kwargs):
        called.append("ceo")
        return make_valid_ceo()

    def mock_market_fail(*args, **kwargs):
        called.append("market")
        raise RuntimeError("Market data provider timeout exception")

    def mock_product(*args, **kwargs):
        called.append("product")
        return make_valid_product()

    with patch("app.orchestration.graph.run_ceo_agent", side_effect=mock_ceo), \
         patch("app.orchestration.graph.run_market_agent", side_effect=mock_market_fail), \
         patch("app.orchestration.graph.run_product_agent", side_effect=mock_product):

        def session_factory():
            return db_session

        final_state = execute_orchestration_sync("proj-orch-fail", session_factory)

    # Graph halted after market failed (product was never called)
    assert called == ["ceo", "market"]
    assert "product" not in called

    # State indicates failure
    assert final_state["execution_status"] == "failed"
    assert final_state["failed_agent"] == "market"
    assert "timeout exception" in final_state["error"].lower()

    # Completed CEO output was preserved!
    assert final_state.get("ceo") is not None
    assert final_state.get("market") is None

    # DB records failure and partial output
    db_session.expire_all()
    updated_proj = db_session.query(Project).filter(Project.id == "proj-orch-fail").first()
    assert updated_proj.execution_status == "failed"
    assert "ceo" in updated_proj.agent_outputs
    assert "market" not in updated_proj.agent_outputs
    assert updated_proj.agent_outputs["_orchestration"]["status"] == "failed"
    assert updated_proj.agent_outputs["_orchestration"]["failed_agent"] == "market"


def test_missing_api_key_halts_cleanly_without_fabrication(db_session, monkeypatch):
    """When GEMINI_API_KEY is not set and no mock is injected, workflow halts with GeminiConfigurationError."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    from app.config import get_settings
    get_settings.cache_clear()

    project = Project(
        id="proj-no-key",
        name="No Key Venture",
        startup_idea="Test missing credentials.",
        industry="CleanTech",
        target_audience="Farmers",
        platform="Mobile",
        budget="$20k",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    def session_factory():
        return db_session

    final_state = execute_orchestration_sync("proj-no-key", session_factory)

    assert final_state["execution_status"] == "failed"
    assert final_state["failed_agent"] == "ceo"
    assert "GEMINI_API_KEY is required" in final_state["error"]
    assert final_state.get("ceo") is None


# ==========================================
# 2. API Endpoints Tests
# ==========================================

def test_api_run_endpoint_triggers_workflow_successfully(client, db_session, registered_user):
    """POST /projects/{id}/run starts background execution and returns HTTP 202."""
    project = Project(
        id="proj-api-run-001",
        name="API Trigger Venture",
        startup_idea="Test API trigger.",
        industry="EdTech",
        target_audience="Students",
        platform="Web",
        budget="$15k",
        execution_status="Ready",
        agent_outputs={},
        user_id=registered_user["user"]["id"],
    )
    db_session.add(project)
    db_session.commit()

    with patch("app.api.projects.execute_orchestration_sync") as mock_exec:
        res = client.post(
            "/projects/proj-api-run-001/run",
            headers=registered_user["headers"],
        )
        assert res.status_code == 202
        data = res.json()
        assert data["id"] == "proj-api-run-001"
        assert data["status"] == "in_progress"
        assert "Multi-agent orchestration workflow started" in data["message"]

    release_project_run("proj-api-run-001")


def test_api_run_duplicate_prevention_returns_409_conflict(client, db_session, registered_user):
    """POST /projects/{id}/run prevents duplicate concurrent executions with HTTP 409."""
    project = Project(
        id="proj-api-dupe",
        name="Concurrent Test",
        startup_idea="Testing mutex lock.",
        industry="B2B SaaS",
        target_audience="Admins",
        platform="Web",
        budget="$50k",
        execution_status="Ready",
        agent_outputs={},
        user_id=registered_user["user"]["id"],
    )
    db_session.add(project)
    db_session.commit()

    # Acquire lock simulating active execution
    acquire_project_run("proj-api-dupe")

    try:
        res = client.post(
            "/projects/proj-api-dupe/run",
            headers=registered_user["headers"],
        )
        assert res.status_code == 409
        assert "already executing" in res.json()["detail"]
    finally:
        release_project_run("proj-api-dupe")


def test_api_run_nonexistent_project_returns_404(client, registered_user):
    """POST /projects/{id}/run returns HTTP 404 for unknown project."""
    res = client.post(
        "/projects/proj-unknown-999/run",
        headers=registered_user["headers"],
    )
    assert res.status_code == 404
    assert "was not found" in res.json()["detail"]


def test_api_get_status_endpoint_returns_progress_and_details(client, db_session, registered_user):
    """GET /projects/{id}/status returns execution status, progress, and metadata."""
    project = Project(
        id="proj-status-check",
        name="Status Check Venture",
        startup_idea="Testing status endpoint.",
        industry="Retail",
        target_audience="Shoppers",
        platform="Mobile",
        budget="$25k",
        execution_status="in_progress",
        agent_outputs={
            "_orchestration": {
                "status": "in_progress",
                "current_agent": "product",
                "progress": 50,
                "completed_agents": ["ceo", "market"],
                "error": None,
                "failed_agent": None,
                "started_at": "2026-10-12T04:00:00Z",
                "completed_at": None,
            }
        },
        user_id=registered_user["user"]["id"],
    )
    db_session.add(project)
    db_session.commit()

    res = client.get(
        "/projects/proj-status-check/status",
        headers=registered_user["headers"],
    )
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == "proj-status-check"
    assert data["status"] == "in_progress"
    assert data["current_agent"] == "product"
    assert data["progress"] == 50
    assert data["completed_agents"] == ["ceo", "market"]
    assert data["error"] is None


def test_api_get_status_nonexistent_returns_404(client, registered_user):
    """GET /projects/{id}/status returns HTTP 404 for unknown project."""
    res = client.get(
        "/projects/proj-unknown-status/status",
        headers=registered_user["headers"],
    )
    assert res.status_code == 404
    assert "was not found" in res.json()["detail"]


def test_schema_validation_failure_halts_workflow_safely(db_session):
    """When an agent produces invalid schema output, the node halts cleanly and marks failure."""
    project = Project(
        id="proj-schema-fail",
        name="Invalid Schema Venture",
        startup_idea="Test schema rejection.",
        industry="Retail",
        target_audience="General",
        platform="Web",
        budget="$10k",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    called = []

    def mock_bad_ceo(*args, **kwargs):
        called.append("ceo")
        raise ValueError("Field 'executiveSummary' is missing required value")

    def mock_market(*args, **kwargs):
        called.append("market")
        return make_valid_market()

    with patch("app.orchestration.graph.run_ceo_agent", side_effect=mock_bad_ceo), \
         patch("app.orchestration.graph.run_market_agent", side_effect=mock_market):

        def session_factory():
            return db_session

        final_state = execute_orchestration_sync("proj-schema-fail", session_factory)

    assert called == ["ceo"]
    assert final_state["execution_status"] == "failed"
    assert final_state["failed_agent"] == "ceo"
    assert "missing required value" in final_state["error"]

    db_session.expire_all()
    updated = db_session.query(Project).filter(Project.id == "proj-schema-fail").first()
    assert updated.execution_status == "failed"
    assert updated.agent_outputs.get("ceo") is None


def test_status_transitions_and_progress_tracking(db_session):
    """Verify state transitions from Ready -> in_progress -> completed with incremental progress."""
    project = Project(
        id="proj-transitions",
        name="Transition Venture",
        startup_idea="Verify status progression.",
        industry="HealthTech",
        target_audience="Doctors",
        platform="Mobile",
        budget="$100k",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    # Pre-execution: Ready
    assert project.execution_status == "Ready"

    with patch("app.orchestration.graph.run_ceo_agent", return_value=make_valid_ceo()), \
         patch("app.orchestration.graph.run_market_agent", return_value=make_valid_market()), \
         patch("app.orchestration.graph.run_product_agent", return_value=make_valid_product()), \
         patch("app.orchestration.graph.run_architecture_agent", return_value=make_valid_architecture()), \
         patch("app.orchestration.graph.run_marketing_agent", return_value=make_valid_marketing()), \
         patch("app.orchestration.graph.run_finance_agent", return_value=make_valid_finance()):

        def session_factory():
            return db_session

        final_state = execute_orchestration_sync("proj-transitions", session_factory)

    # Post-execution: Completed
    assert final_state["execution_status"] == "completed"
    assert final_state["progress"] == 100
    assert final_state["current_agent"] is None
    assert final_state["completed_at"] is not None

    db_session.expire_all()
    updated = db_session.query(Project).filter(Project.id == "proj-transitions").first()
    assert updated.execution_status == "completed"
    meta = updated.agent_outputs["_orchestration"]
    assert meta["status"] == "completed"
    assert meta["progress"] == 100
    assert len(meta["completed_agents"]) == 6


def test_ready_project_with_legacy_placeholder_outputs_runs_all_agents(db_session):
    """A Ready project without _orchestration metadata must execute all 6 agents, not skip them."""
    from app.schemas.project import generate_initial_blueprint

    placeholder = generate_initial_blueprint(
        title="Placeholder Venture",
        idea="Test placeholder override.",
        industry="B2B SaaS",
        target_audience="Founders",
        budget="$10k",
        platform="Web",
    )
    project = Project(
        id="proj-placeholder-override",
        name="Placeholder Venture",
        startup_idea="Test placeholder override.",
        industry="B2B SaaS",
        target_audience="Founders",
        platform="Web",
        budget="$10k",
        execution_status="Ready",
        agent_outputs=placeholder,
    )
    db_session.add(project)
    db_session.commit()

    called = []

    def track(name, factory):
        def _fn(*args, **kwargs):
            called.append(name)
            return factory()
        return _fn

    with patch("app.orchestration.graph.run_ceo_agent", side_effect=track("ceo", make_valid_ceo)), \
         patch("app.orchestration.graph.run_market_agent", side_effect=track("market", make_valid_market)), \
         patch("app.orchestration.graph.run_product_agent", side_effect=track("product", make_valid_product)), \
         patch("app.orchestration.graph.run_architecture_agent", side_effect=track("architecture", make_valid_architecture)), \
         patch("app.orchestration.graph.run_marketing_agent", side_effect=track("marketing", make_valid_marketing)), \
         patch("app.orchestration.graph.run_finance_agent", side_effect=track("finance", make_valid_finance)):

        def session_factory():
            return db_session

        final_state = execute_orchestration_sync("proj-placeholder-override", session_factory)

    assert called == ["ceo", "market", "product", "architecture", "marketing", "finance"]
    assert final_state["execution_status"] == "completed"
    db_session.expire_all()
    updated = db_session.query(Project).filter(Project.id == "proj-placeholder-override").first()
    assert updated.agent_outputs["ceo"]["executiveSummary"] == "Visionary orchestrator for autonomous logistics."


def test_created_project_starts_with_empty_agent_outputs(client: TestClient, registered_user):
    """POST /projects without explicit outputs starts empty instead of fabricating placeholders."""
    res = client.post(
        "/projects",
        headers=registered_user["headers"],
        json={
            "name": "Clean Empty Venture",
            "startup_idea": "Should begin with empty agent_outputs until agents execute.",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["execution_status"] == "Ready"
    assert data["agent_outputs"] == {}
    assert data["blueprint"] == {}


def test_global_orchestrator_timeout_halts_and_preserves_completed_outputs(db_session, monkeypatch):
    """When ORCHESTRATOR_TIMEOUT_SECONDS expires mid-run, pipeline halts and preserves completed agents."""
    import time

    monkeypatch.setenv("ORCHESTRATOR_TIMEOUT_SECONDS", "1")
    from app.config import get_settings
    get_settings.cache_clear()

    project = Project(
        id="proj-global-timeout",
        name="Timeout Venture",
        startup_idea="Testing global orchestration timeout enforcement.",
        industry="FinTech",
        target_audience="Teams",
        platform="Web",
        budget="15000",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    called = []

    def slow_ceo(*args, **kwargs):
        called.append("ceo")
        time.sleep(1.15)
        return make_valid_ceo()

    def should_not_run_market(*args, **kwargs):
        called.append("market")
        return make_valid_market()

    try:
        with patch("app.orchestration.graph.run_ceo_agent", side_effect=slow_ceo), \
             patch("app.orchestration.graph.run_market_agent", side_effect=should_not_run_market):

            def session_factory():
                return db_session

            final_state = execute_orchestration_sync("proj-global-timeout", session_factory)

        assert called == ["ceo"]
        assert final_state["execution_status"] == "failed"
        assert "global orchestration timeout" in (final_state.get("error") or "").lower()
        assert final_state.get("ceo") is not None
        assert final_state.get("market") is None

        db_session.expire_all()
        updated = db_session.query(Project).filter(Project.id == "proj-global-timeout").first()
        assert updated.execution_status == "failed"
        assert "ceo" in updated.agent_outputs
        assert "market" not in updated.agent_outputs
    finally:
        monkeypatch.delenv("ORCHESTRATOR_TIMEOUT_SECONDS", raising=False)
        get_settings.cache_clear()


def test_retry_after_failure_resumes_without_duplicating_completed_agents(db_session):
    """Retrying a failed workflow resumes from the pending agent without duplicating completed ones."""
    project = Project(
        id="proj-retry-dedupe",
        name="Retry Resume Venture",
        startup_idea="Testing clean resumption after mid-pipeline failure.",
        industry="B2B SaaS",
        target_audience="Founders",
        platform="Web",
        budget="25000",
        execution_status="Ready",
        agent_outputs={},
    )
    db_session.add(project)
    db_session.commit()

    run1_calls = []

    def fail_product(*args, **kwargs):
        run1_calls.append("product")
        raise RuntimeError("503 Service Unavailable")

    with patch("app.orchestration.graph.run_ceo_agent", side_effect=lambda *a, **kw: (run1_calls.append("ceo"), make_valid_ceo())[1]), \
         patch("app.orchestration.graph.run_market_agent", side_effect=lambda *a, **kw: (run1_calls.append("market"), make_valid_market())[1]), \
         patch("app.orchestration.graph.run_product_agent", side_effect=fail_product):
        first_state = execute_orchestration_sync("proj-retry-dedupe", lambda: db_session)

    assert run1_calls == ["ceo", "market", "product"]
    assert first_state["execution_status"] == "failed"
    assert first_state["failed_agent"] == "product"

    run2_calls = []
    with patch("app.orchestration.graph.run_ceo_agent", side_effect=lambda *a, **kw: (run2_calls.append("ceo"), make_valid_ceo())[1]), \
         patch("app.orchestration.graph.run_market_agent", side_effect=lambda *a, **kw: (run2_calls.append("market"), make_valid_market())[1]), \
         patch("app.orchestration.graph.run_product_agent", side_effect=lambda *a, **kw: (run2_calls.append("product"), make_valid_product())[1]), \
         patch("app.orchestration.graph.run_architecture_agent", side_effect=lambda *a, **kw: (run2_calls.append("architecture"), make_valid_architecture())[1]), \
         patch("app.orchestration.graph.run_marketing_agent", side_effect=lambda *a, **kw: (run2_calls.append("marketing"), make_valid_marketing())[1]), \
         patch("app.orchestration.graph.run_finance_agent", side_effect=lambda *a, **kw: (run2_calls.append("finance"), make_valid_finance())[1]):
        second_state = execute_orchestration_sync("proj-retry-dedupe", lambda: db_session)

    assert run2_calls == ["product", "architecture", "marketing", "finance"]
    assert second_state["execution_status"] == "completed"
    assert sorted(second_state["completed_agents"]) == [
        "architecture",
        "ceo",
        "finance",
        "market",
        "marketing",
        "product",
    ]
    assert len(second_state["completed_agents"]) == 6

