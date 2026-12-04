"""Pydantic v2 schemas for the six specialist AI agents.

Matches the frontend TypeScript contracts (frontend/src/types/project.ts) exactly:
1. CeoBlueprint
2. MarketResearchBlueprint
3. ProductDesignerBlueprint
4. SoftwareArchitectBlueprint
5. MarketingBlueprint
6. FinanceBlueprint
7. ConsolidatedProjectBlueprint
"""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


# ==========================================
# 1. CEO Agent Schemas
# ==========================================

class StrategicObjective(BaseModel):
    quarter: str = Field(..., min_length=1, description="Timeline quarter/phase (e.g., 'Phase 1 (MVP)')")
    goal: str = Field(..., min_length=1, description="Specific objective goal")
    kpi: str = Field(..., min_length=1, description="Target KPI or success metric")

    model_config = ConfigDict(extra="forbid")


class RiskMitigation(BaseModel):
    risk: str = Field(..., min_length=1, description="Identified risk")
    severity: Literal["Low", "Medium", "High"] = Field(..., description="Risk severity level")
    mitigation: str = Field(..., min_length=1, description="Mitigation strategy")

    model_config = ConfigDict(extra="forbid")


class CeoBlueprint(BaseModel):
    executiveSummary: str = Field(..., min_length=1, description="High-level venture summary")
    problemStatement: str = Field(..., min_length=1, description="Market pain and problem context")
    solutionOverview: str = Field(..., min_length=1, description="Proposed high-impact solution")
    valueProposition: list[str] = Field(..., min_length=1, description="Key pillars of value proposition")
    strategicObjectives: list[StrategicObjective] = Field(..., min_length=1, description="Phased strategic roadmap")
    riskMitigationMatrix: list[RiskMitigation] = Field(..., min_length=1, description="Core risks and contingencies")

    model_config = ConfigDict(extra="forbid")


# ==========================================
# 2. Market Research Agent Schemas
# ==========================================

class MarketSize(BaseModel):
    tam: str = Field(..., min_length=1, description="Total Addressable Market (e.g., '$14.5 Billion')")
    sam: str = Field(..., min_length=1, description="Serviceable Addressable Market (e.g., '$2.8 Billion')")
    som: str = Field(..., min_length=1, description="Serviceable Obtainable Market (e.g., '$180 Million')")
    description: str = Field(..., min_length=1, description="Methodology & segmentation context")

    model_config = ConfigDict(extra="forbid")


class CustomerPersona(BaseModel):
    name: str = Field(..., min_length=1, description="Persona name/archetype")
    role: str = Field(..., min_length=1, description="Professional or user role")
    painPoints: list[str] = Field(..., min_length=1, description="Identified pain points")
    buyingMotivation: str = Field(..., min_length=1, description="Trigger for purchasing/adoption")

    model_config = ConfigDict(extra="forbid")


class Competitor(BaseModel):
    name: str = Field(..., min_length=1, description="Competitor name")
    type: Literal["Direct", "Indirect"] = Field(..., description="Competition classification")
    strengths: str = Field(..., min_length=1, description="Key strengths")
    weaknesses: str = Field(..., min_length=1, description="Identified vulnerabilities")
    ourDifferentiator: str = Field(..., min_length=1, description="How the venture wins against them")

    model_config = ConfigDict(extra="forbid")


class MarketResearchBlueprint(BaseModel):
    marketSize: MarketSize = Field(..., description="TAM/SAM/SOM breakdown")
    customerPersonas: list[CustomerPersona] = Field(..., min_length=1, description="Target customer profiles")
    competitors: list[Competitor] = Field(..., min_length=1, description="Competitive landscape")
    marketTailwinds: list[str] = Field(..., min_length=1, description="Industry tailwinds and trends")

    model_config = ConfigDict(extra="forbid")


# ==========================================
# 3. Product Designer Agent Schemas
# ==========================================

class MvpFeature(BaseModel):
    feature: str = Field(..., min_length=1, description="Feature name")
    description: str = Field(..., min_length=1, description="Functional specification")
    priority: Literal["Must Have", "Should Have", "Nice to Have"] = Field(..., description="MoSCoW priority")

    model_config = ConfigDict(extra="forbid")


class UserJourneyStep(BaseModel):
    step: int = Field(..., ge=1, description="Step sequence number")
    title: str = Field(..., min_length=1, description="Step title")
    userAction: str = Field(..., min_length=1, description="Action taken by the user")
    systemResponse: str = Field(..., min_length=1, description="System reaction/output")

    model_config = ConfigDict(extra="forbid")


class ProductDesignerBlueprint(BaseModel):
    corePhilosophy: str = Field(..., min_length=1, description="Product design philosophy")
    mvpFeatures: list[MvpFeature] = Field(..., min_length=1, description="Prioritized feature catalog")
    v2Roadmap: list[str] = Field(..., min_length=1, description="Post-MVP roadmap items")
    userJourney: list[UserJourneyStep] = Field(..., min_length=1, description="End-to-end user experience flow")
    designPrinciples: list[str] = Field(..., min_length=1, description="Guiding UX design principles")

    model_config = ConfigDict(extra="forbid")


# ==========================================
# 4. Software Architect Agent Schemas
# ==========================================

class TechStackItem(BaseModel):
    category: str = Field(..., min_length=1, description="Layer (e.g., 'Frontend UI', 'Backend API')")
    recommendation: str = Field(..., min_length=1, description="Chosen technologies")
    rationale: str = Field(..., min_length=1, description="Architectural justification")

    model_config = ConfigDict(extra="forbid")


class CoreService(BaseModel):
    service: str = Field(..., min_length=1, description="Service name")
    purpose: str = Field(..., min_length=1, description="Operational purpose")
    protocol: str = Field(..., min_length=1, description="Communication protocol (e.g., 'REST / FastAPI')")

    model_config = ConfigDict(extra="forbid")


class DatabaseTablePreview(BaseModel):
    table: str = Field(..., min_length=1, description="Database table name")
    keyFields: list[str] = Field(..., min_length=1, description="Key columns and constraints")

    model_config = ConfigDict(extra="forbid")


class SoftwareArchitectBlueprint(BaseModel):
    techStack: list[TechStackItem] = Field(..., min_length=1, description="Full-stack technology recommendations")
    architectureSummary: str = Field(..., min_length=1, description="High-level systems architecture design")
    coreServices: list[CoreService] = Field(..., min_length=1, description="Modular service decomposition")
    databaseSchemaPreview: list[DatabaseTablePreview] = Field(..., min_length=1, description="Relational data models")
    securityAndScalability: list[str] = Field(..., min_length=1, description="Security and scaling protocols")

    model_config = ConfigDict(extra="forbid")


# ==========================================
# 5. Marketing Agent Schemas
# ==========================================

class AcquisitionChannel(BaseModel):
    channel: str = Field(..., min_length=1, description="Acquisition channel name")
    strategy: str = Field(..., min_length=1, description="Tactical execution strategy")
    expectedCac: str = Field(..., min_length=1, description="Projected customer acquisition cost")
    timeframe: str = Field(..., min_length=1, description="Implementation window (e.g., 'Month 1-3')")

    model_config = ConfigDict(extra="forbid")


class LaunchMilestone(BaseModel):
    week: str = Field(..., min_length=1, description="Time marker (e.g., 'Week 1')")
    activity: str = Field(..., min_length=1, description="Key launch milestone activity")
    deliverable: str = Field(..., min_length=1, description="Expected tangible deliverable")

    model_config = ConfigDict(extra="forbid")


class MarketingBlueprint(BaseModel):
    positioningStatement: str = Field(..., min_length=1, description="Market positioning statement")
    goBorderStrategy: str = Field(..., min_length=1, description="Go-to-market distribution strategy")
    acquisitionChannels: list[AcquisitionChannel] = Field(..., min_length=1, description="Target acquisition channels")
    launchMilestones: list[LaunchMilestone] = Field(..., min_length=1, description="Staged launch timeline")
    contentGrowthLoops: list[str] = Field(..., min_length=1, description="Organic growth and referral mechanics")

    model_config = ConfigDict(extra="forbid")


# ==========================================
# 6. Financial Planning Agent Schemas
# ==========================================

class PricingTier(BaseModel):
    tier: str = Field(..., min_length=1, description="Tier name (e.g., 'Starter', 'Pro')")
    price: str = Field(..., min_length=1, description="Price per period (e.g., '$49 / mo')")
    features: list[str] = Field(..., min_length=1, description="Included features")
    targetAudience: str = Field(..., min_length=1, description="Target customer segment")

    model_config = ConfigDict(extra="forbid")


class UnitEconomic(BaseModel):
    metric: str = Field(..., min_length=1, description="Financial metric (e.g., 'Gross Margin')")
    projectedValue: str = Field(..., min_length=1, description="Projected target figure")
    context: str = Field(..., min_length=1, description="Business context / assumptions")

    model_config = ConfigDict(extra="forbid")


class MonthlyProjection(BaseModel):
    month: str = Field(..., min_length=1, description="Projection milestone (e.g., 'Month 1')")
    users: int = Field(..., ge=0, description="Active user or account volume")
    mrr: str = Field(..., min_length=1, description="Monthly Recurring Revenue")
    burnRate: str = Field(..., min_length=1, description="Monthly operational burn rate")

    model_config = ConfigDict(extra="forbid")


class RunwayAndBreakeven(BaseModel):
    estimatedRunway: str = Field(..., min_length=1, description="Projected runway duration")
    breakevenHorizon: str = Field(..., min_length=1, description="Expected breakeven timeline")
    capitalRequirement: str = Field(..., min_length=1, description="Required capital injection")

    model_config = ConfigDict(extra="forbid")


class FinanceBlueprint(BaseModel):
    monetizationModel: str = Field(..., min_length=1, description="Business monetization model")
    pricingTiers: list[PricingTier] = Field(..., min_length=1, description="Pricing plans")
    unitEconomics: list[UnitEconomic] = Field(..., min_length=1, description="Unit economics metrics")
    monthlyProjections: list[MonthlyProjection] = Field(..., min_length=1, description="12-month financial projections")
    runwayAndBreakeven: RunwayAndBreakeven = Field(..., description="Runway and breakeven horizons")

    model_config = ConfigDict(extra="forbid")


# ==========================================
# Consolidated 6-Agent Project Blueprint
# ==========================================

class ConsolidatedProjectBlueprint(BaseModel):
    ceo: CeoBlueprint = Field(..., description="CEO agent blueprint output")
    market: MarketResearchBlueprint = Field(..., description="Market research agent output")
    product: ProductDesignerBlueprint = Field(..., description="Product designer agent output")
    architecture: SoftwareArchitectBlueprint = Field(..., description="Software architect agent output")
    marketing: MarketingBlueprint = Field(..., description="Marketing agent output")
    finance: FinanceBlueprint = Field(..., description="Financial planning agent output")

    model_config = ConfigDict(extra="forbid")
