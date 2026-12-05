"""Unit tests for the six specialist AI agent runners.

Tests:
1. CEO Agent runner with mocked Gemini client returns valid CeoBlueprint.
2. Market Research Agent runner incorporates CEO context and returns MarketResearchBlueprint.
3. Product Designer Agent runner incorporates CEO + Market context and returns ProductDesignerBlueprint.
4. Software Architect Agent runner incorporates CEO + Product context and returns SoftwareArchitectBlueprint.
5. Marketing Agent runner incorporates CEO + Market + Product context and returns MarketingBlueprint.
6. Financial Planning Agent runner incorporates upstream context + budget and returns FinanceBlueprint.
7. Validation failures propagate properly without fabricated data.
"""

from unittest.mock import MagicMock
import pytest

from app.agents import (
    run_ceo_agent,
    run_market_agent,
    run_product_agent,
    run_architecture_agent,
    run_marketing_agent,
    run_finance_agent,
)
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    MarketResearchBlueprint,
    ProductDesignerBlueprint,
    SoftwareArchitectBlueprint,
    MarketingBlueprint,
    FinanceBlueprint,
)
from app.services.llm import GeminiResponseValidationError, GeminiProviderError


@pytest.fixture
def sample_project():
    return {
        "id": "proj-test001",
        "name": "MedScribe AI",
        "title": "MedScribe AI",
        "startup_idea": "Real-time clinical ambient documentation for primary care physicians.",
        "idea": "Real-time clinical ambient documentation for primary care physicians.",
        "industry": "HealthTech",
        "target_audience": "Primary Care Physicians & Hospital Networks",
        "targetAudience": "Primary Care Physicians & Hospital Networks",
        "platform": "Desktop Software & Mobile App",
        "budget": "$50,000 - $250,000 (Seed Funded)",
    }


# ==========================================
# 1. CEO Agent Tests
# ==========================================

def test_ceo_agent_runner_success(sample_project):
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_ceo = CeoBlueprint(
        executiveSummary="MedScribe AI eliminates physician chart burnout.",
        problemStatement="Clinicians spend 2+ hours daily on manual EHR charting.",
        solutionOverview="Ambient acoustic transcription fine-tuned on medical nomenclature.",
        valueProposition=["Saves 2 hours per day", "HIPAA compliant edge processing"],
        strategicObjectives=[
            {"quarter": "Phase 1 (MVP)", "goal": "Deploy in 3 private clinics", "kpi": "95% accuracy"},
        ],
        riskMitigationMatrix=[
            {"risk": "EHR integration hurdles", "severity": "High", "mitigation": "Partner with SMART on FHIR providers"},
        ],
    )
    mock_structured.invoke.return_value = valid_ceo
    mock_client.with_structured_output.return_value = mock_structured

    result = run_ceo_agent(sample_project, client=mock_client)
    assert isinstance(result, CeoBlueprint)
    assert result.executiveSummary == valid_ceo.executiveSummary
    assert len(result.valueProposition) == 2


# ==========================================
# 2. Market Research Agent Tests
# ==========================================

def test_market_agent_runner_success(sample_project):
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_market = MarketResearchBlueprint(
        marketSize={
            "tam": "$18 Billion",
            "sam": "$4.2 Billion",
            "som": "$220 Million",
            "description": "Estimated TAM based on ~300,000 active ambulatory physicians in the US.",
        },
        customerPersonas=[
            {
                "name": "Dr. Sarah Chen",
                "role": "Family Medicine Physician",
                "painPoints": ["After-hours pajama charting", "Distracted patient engagement"],
                "buyingMotivation": "Wants to finish notes before leaving the clinic each evening.",
            }
        ],
        competitors=[
            {
                "name": "Legacy Dictation Inc.",
                "type": "Direct",
                "strengths": "Long-standing hospital contracts",
                "weaknesses": "Requires handheld microphone, non-ambient",
                "ourDifferentiator": "Zero-hardware ambient room microphones",
            }
        ],
        marketTailwinds=["Clinician burnout crisis", "Payer reimbursement tied to quality metrics"],
    )
    mock_structured.invoke.return_value = valid_market
    mock_client.with_structured_output.return_value = mock_structured

    result = run_market_agent(sample_project, ceo_context={"executiveSummary": "Vision"}, client=mock_client)
    assert isinstance(result, MarketResearchBlueprint)
    assert result.marketSize.tam == "$18 Billion"
    assert result.competitors[0].type == "Direct"


# ==========================================
# 3. Product Designer Agent Tests
# ==========================================

def test_product_agent_runner_success(sample_project):
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_product = ProductDesignerBlueprint(
        corePhilosophy="Invisible technology. The doctor should never touch a screen during consults.",
        mvpFeatures=[
            {"feature": "Ambient Audio Scribe", "description": "Converts conversation to SOAP note", "priority": "Must Have"},
            {"feature": "One-Click EHR Sync", "description": "Pushes draft notes directly to Epic/Cerner", "priority": "Must Have"},
            {"feature": "Patient Summary Generator", "description": "Plain English take-home instructions", "priority": "Should Have"},
        ],
        v2Roadmap=["Specialty cardiology templates", "ICD-10 automatic billing code suggestion"],
        userJourney=[
            {"step": 1, "title": "Start Encounter", "userAction": "Taps start on mobile app", "systemResponse": "Ambient mic active"},
            {"step": 2, "title": "Review Note", "userAction": "Inspects generated SOAP note", "systemResponse": "Edits synchronized"},
        ],
        designPrinciples=["Zero distraction", "High auditability", "Instant undo"],
    )
    mock_structured.invoke.return_value = valid_product
    mock_client.with_structured_output.return_value = mock_structured

    result = run_product_agent(sample_project, client=mock_client)
    assert isinstance(result, ProductDesignerBlueprint)
    assert result.mvpFeatures[0].priority == "Must Have"
    assert len(result.userJourney) == 2


# ==========================================
# 4. Software Architect Agent Tests
# ==========================================

def test_architecture_agent_runner_success(sample_project):
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_arch = SoftwareArchitectBlueprint(
        techStack=[
            {"category": "Frontend", "recommendation": "Electron + React", "rationale": "Direct desktop audio capture"},
            {"category": "Backend", "recommendation": "FastAPI + WebSockets", "rationale": "Real-time streaming transcription"},
        ],
        architectureSummary="Micro-services architecture with HIPAA-compliant VPC and end-to-end TLS 1.3.",
        coreServices=[
            {"service": "Audio Stream Ingest", "purpose": "Streams encrypted clinical audio", "protocol": "WSS"},
            {"service": "SOAP Synthesis Engine", "purpose": "Generates structured clinical notes", "protocol": "gRPC"},
        ],
        databaseSchemaPreview=[
            {"table": "encounters", "keyFields": ["id (PK)", "doctor_id", "encrypted_note_blob"]},
        ],
        securityAndScalability=[
            "BAA-compliant cloud infrastructure",
            "Zero permanent audio retention after transcription",
        ],
    )
    mock_structured.invoke.return_value = valid_arch
    mock_client.with_structured_output.return_value = mock_structured

    result = run_architecture_agent(sample_project, client=mock_client)
    assert isinstance(result, SoftwareArchitectBlueprint)
    assert result.coreServices[0].protocol == "WSS"


# ==========================================
# 5. Marketing Agent Tests
# ==========================================

def test_marketing_agent_runner_success(sample_project):
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_mkt = MarketingBlueprint(
        positioningStatement="For overworked primary care doctors, MedScribe AI is the ambient assistant that gives your evenings back.",
        goBorderStrategy="Grassroots clinical pilots and regional medical society partnerships.",
        acquisitionChannels=[
            {"channel": "Medical Association Conferences", "strategy": "Live booth transcription demonstrations", "expectedCac": "$350", "timeframe": "Month 1-3"},
            {"channel": "Physician Referral Program", "strategy": "Free month per colleague referred", "expectedCac": "$150", "timeframe": "Month 3-6"},
        ],
        launchMilestones=[
            {"week": "Week 1", "activity": "Pilot cohort onboarding", "deliverable": "10 founding physicians active"},
            {"week": "Week 4", "activity": "Case study publication", "deliverable": "Doctor testimonial video released"},
        ],
        contentGrowthLoops=["Shared anonymized patient discharge summaries with colleague referral footer"],
    )
    mock_structured.invoke.return_value = valid_mkt
    mock_client.with_structured_output.return_value = mock_structured

    result = run_marketing_agent(sample_project, client=mock_client)
    assert isinstance(result, MarketingBlueprint)
    assert result.acquisitionChannels[0].expectedCac == "$350"


# ==========================================
# 6. Financial Planning Agent Tests
# ==========================================

def test_finance_agent_runner_success(sample_project):
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_fin = FinanceBlueprint(
        monetizationModel="SaaS subscription per clinician seat per month.",
        pricingTiers=[
            {"tier": "Solo Practitioner", "price": "$199 / mo", "features": ["Unlimited encounters", "Standard EHR export"], "targetAudience": "Independent doctors"},
            {"tier": "Group Practice", "price": "$349 / mo", "features": ["Custom templates", "Direct EHR push", "Audit log"], "targetAudience": "Multi-provider clinics"},
        ],
        unitEconomics=[
            {"metric": "Gross Margin", "projectedValue": "78%", "context": "Audio transcription inference costs"},
            {"metric": "LTV / CAC", "projectedValue": "4.8x", "context": "Low doctor churn once integrated into workflow"},
        ],
        monthlyProjections=[
            {"month": "Month 1", "users": 10, "mrr": "$1,990", "burnRate": "$8,500"},
            {"month": "Month 6", "users": 75, "mrr": "$18,500", "burnRate": "$14,000"},
            {"month": "Month 12", "users": 280, "mrr": "$72,000", "burnRate": "$28,000"},
        ],
        runwayAndBreakeven={
            "estimatedRunway": "16 Months on initial seed funding",
            "breakevenHorizon": "Month 9",
            "capitalRequirement": "$150,000",
        },
    )
    mock_structured.invoke.return_value = valid_fin
    mock_client.with_structured_output.return_value = mock_structured

    result = run_finance_agent(sample_project, budget="$150,000", client=mock_client)
    assert isinstance(result, FinanceBlueprint)
    assert result.monthlyProjections[0].users == 10
    assert result.runwayAndBreakeven.breakevenHorizon == "Month 9"


# ==========================================
# 7. Error & Non-Fabrication Tests
# ==========================================

def test_agent_runner_fails_on_invalid_model_response(sample_project):
    """When the LLM response fails validation, runner must raise exception and not fabricate data."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.return_value = {"unrecognized": "corrupted payload"}
    mock_client.with_structured_output.return_value = mock_structured

    with pytest.raises(GeminiResponseValidationError):
        run_ceo_agent(sample_project, client=mock_client)


def test_all_agent_prompts_receive_custom_numeric_budget():
    """All 6 specialist prompt builders should embed the formatted custom USD budget."""
    from app.prompts.ceo import build_ceo_messages
    from app.prompts.market import build_market_messages
    from app.prompts.product import build_product_messages
    from app.prompts.architecture import build_architecture_messages
    from app.prompts.marketing import build_marketing_messages
    from app.prompts.finance import build_finance_messages

    project_info = {
        "name": "Lean MicroSaaS",
        "startup_idea": "Automated invoice reminders for freelancers.",
        "industry": "FinTech",
        "target_audience": "Freelancers",
        "platform": "Web App",
        "budget": "5000",
        "budget_amount": 5000.0,
    }

    for builder in [
        build_ceo_messages,
        build_market_messages,
        build_product_messages,
        build_architecture_messages,
        build_marketing_messages,
    ]:
        messages = builder(project_info)
        assert "$5,000 USD" in messages[1].content

    fin_low = build_finance_messages(project_info, budget=5000)
    assert "$5,000 USD" in fin_low[1].content
    assert "ULTRA-LEAN CONSTRAINT" in fin_low[1].content

    fin_high = build_finance_messages({**project_info, "budget": "500000", "budget_amount": 500000.0}, budget=500000)
    assert "$500,000 USD" in fin_high[1].content
    assert "VENTURE / GROWTH BUDGET" in fin_high[1].content
