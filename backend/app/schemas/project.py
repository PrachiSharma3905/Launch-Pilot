"""Pydantic schemas for project creation, validation, and responses."""

from typing import Any
from pydantic import BaseModel, ConfigDict, Field, model_validator


def generate_initial_blueprint(
    title: str,
    idea: str,
    industry: str,
    target_audience: str,
    budget: str,
    platform: str,
) -> dict[str, Any]:
    """Generate initial structured blueprint skeleton for 6 agents."""
    return {
        "ceo": {
            "executiveSummary": f"{title} targets {industry} disruption for {target_audience or 'core customers'}, deployed as {platform} with capital allocation of {budget or 'bootstrapped capital'}.",
            "problemStatement": f"Current operators in {industry} suffer from manual friction and fragmented workflows when tackling {idea[:80]}...",
            "solutionOverview": f"An intelligent automated solution executing: {idea}",
            "valueProposition": [
                f"Built specifically for {target_audience or 'modern operators'}",
                f"Optimized for {platform} deployment with low operational overhead",
                f"Engineered to launch within {budget or 'current budget'}",
            ],
            "strategicObjectives": [
                {"quarter": "Phase 1 (MVP)", "goal": "Beta validation with 10 founding accounts", "kpi": "85% retention"},
                {"quarter": "Phase 2 (Scale)", "goal": "Launch self-serve onboarding tier", "kpi": "$10k MRR"},
            ],
            "riskMitigationMatrix": [
                {"risk": "User adoption inertia", "severity": "Medium", "mitigation": "Provide frictionless 14-day trial"},
                {"risk": "Competitive alternatives", "severity": "Medium", "mitigation": f"Focus on vertical differentiation in {industry}"},
            ],
        },
        "market": {
            "marketSize": {
                "tam": "$14.5 Billion",
                "sam": "$2.8 Billion",
                "som": "$180 Million",
                "description": f"Target addressable segment across {industry} operators.",
            },
            "customerPersonas": [
                {
                    "name": "Lead Champion",
                    "role": f"Operational Decision Maker in {industry}",
                    "painPoints": [
                        "Excessive hours lost on repetitive manual tasks",
                        "Fragmented analytics across legacy software",
                    ],
                    "buyingMotivation": "Needs an automated solution that delivers clear ROI within 30 days.",
                }
            ],
            "competitors": [
                {
                    "name": "Legacy Incumbent",
                    "type": "Direct",
                    "strengths": "Established market presence",
                    "weaknesses": "Complex implementation and legacy codebase",
                    "ourDifferentiator": f"Modern, automated {platform} workflow",
                }
            ],
            "marketTailwinds": [
                f"Growing demand for vertical software in {industry}",
                "Accelerated adoption of automated business workflows",
            ],
        },
        "product": {
            "corePhilosophy": "Simplicity first. The core workflow must be executable in under 3 clicks.",
            "mvpFeatures": [
                {"feature": "Core Execution Engine", "description": idea, "priority": "Must Have"},
                {"feature": "Real-time Metrics Dashboard", "description": "Status tracking and key milestones", "priority": "Must Have"},
                {"feature": "Export & Collaboration Bridge", "description": "One-click export and shared workspaces", "priority": "Should Have"},
            ],
            "v2Roadmap": [
                "Custom automation triggers",
                "Advanced third-party ecosystem integrations",
            ],
            "userJourney": [
                {"step": 1, "title": "Onboarding", "userAction": "Configures project settings", "systemResponse": "Workspace ready in 30 seconds"},
                {"step": 2, "title": "Run Pipeline", "userAction": "Executes primary task", "systemResponse": "Generates structured output"},
            ],
            "designPrinciples": ["Zero clutter interface", "Responsive layout", "High feedback visibility"],
        },
        "architecture": {
            "techStack": [
                {"category": "Frontend UI", "recommendation": "Next.js 16 + React 19 + Tailwind CSS", "rationale": "Fast client rendering and responsive SaaS layout"},
                {"category": "Backend API", "recommendation": "FastAPI + Python 3.12 + Pydantic v2", "rationale": "High-throughput asynchronous endpoints and validation"},
                {"category": "Database", "recommendation": "SQLite (dev) / PostgreSQL (prod) via SQLAlchemy", "rationale": "Relational transactional persistence"},
            ],
            "architectureSummary": f"Decoupled microservice architecture with Next.js frontend consuming FastAPI endpoints, persisting to SQLite.",
            "coreServices": [
                {"service": "Web Application", "purpose": "Delivers user dashboard and interfaces", "protocol": "HTTPS"},
                {"service": "API Gateway", "purpose": "Validates requests and serves project CRUD", "protocol": "REST / FastAPI"},
            ],
            "databaseSchemaPreview": [
                {"table": "projects", "keyFields": ["id (PK)", "name", "startup_idea", "industry", "execution_status", "agent_outputs"]},
            ],
            "securityAndScalability": [
                "CORS origin verification for trusted frontend client",
                "Pydantic input validation and structured error handling",
            ],
        },
        "marketing": {
            "positioningStatement": f"For {target_audience or 'modern operators'} needing a reliable way to solve key workflow bottlenecks in {industry}, {title} is the {platform} that delivers proven results.",
            "goBorderStrategy": f"Product-led growth and direct community engagement within {industry}.",
            "acquisitionChannels": [
                {"channel": f"Niche {industry} Online Communities", "strategy": "Practical case studies and workflows", "expectedCac": "$65", "timeframe": "Month 1-3"},
                {"channel": "Direct Inbound & Organic Search", "strategy": "High-intent solution keywords", "expectedCac": "$35", "timeframe": "Month 3-6"},
            ],
            "launchMilestones": [
                {"week": "Week 1", "activity": "Closed beta with initial cohort", "deliverable": "Collect initial user feedback"},
                {"week": "Week 4", "activity": "Public launch on product platforms", "deliverable": "100+ active workspaces"},
            ],
            "contentGrowthLoops": ["Exportable verified milestone reports and collaborative invitations"],
        },
        "finance": {
            "monetizationModel": "Tiered SaaS subscription model.",
            "pricingTiers": [
                {"tier": "Starter", "price": "$29 / mo", "features": ["Core features", "Single seat", "Standard reports"], "targetAudience": "Solo founders & small teams"},
                {"tier": "Pro", "price": "$79 / mo", "features": ["Full feature suite", "Up to 5 team seats", "Priority support"], "targetAudience": "Growing businesses"},
            ],
            "unitEconomics": [
                {"metric": "Gross Margin", "projectedValue": "86%", "context": "Low infrastructure operating expenditure"},
                {"metric": "Target Payback Period", "projectedValue": "2.2 Months", "context": "Rapid organic acquisition"},
            ],
            "monthlyProjections": [
                {"month": "Month 1", "users": 10, "mrr": "$490", "burnRate": "$1,800"},
                {"month": "Month 6", "users": 120, "mrr": "$6,800", "burnRate": "$4,000"},
                {"month": "Month 12", "users": 420, "mrr": "$24,500", "burnRate": "$8,500"},
            ],
            "runwayAndBreakeven": {
                "estimatedRunway": f"Designed to launch within {budget or 'initial capital'}",
                "breakevenHorizon": "Month 6 (projected cash flow positive)",
                "capitalRequirement": "Capital-efficient launch",
            },
        },
    }


class ProjectCreate(BaseModel):
    """Payload for creating a new startup project."""

    name: str | None = Field(default=None, description="Project name")
    title: str | None = Field(default=None, description="Alternative name/title")
    startup_idea: str | None = Field(default=None, description="Startup idea description")
    idea: str | None = Field(default=None, description="Alternative idea field")
    industry: str = Field(default="B2B SaaS")
    target_audience: str | None = Field(default=None)
    targetAudience: str | None = Field(default=None)
    platform: str = Field(default="Web Application (SaaS)")
    budget: str = Field(default="$10,000 - $50,000 (Pre-Seed / Angel)")
    execution_status: str | None = Field(default=None)
    status: str | None = Field(default=None)
    agent_outputs: dict[str, Any] | None = Field(default=None)
    blueprint: dict[str, Any] | None = Field(default=None)

    @model_validator(mode="after")
    def resolve_fields_and_validate(self) -> "ProjectCreate":
        # Resolve name
        resolved_name = (self.name or self.title or "").strip()
        if not resolved_name:
            # If name is omitted, derive a default title from idea
            resolved_idea = (self.startup_idea or self.idea or "").strip()
            if resolved_idea:
                words = resolved_idea.split()
                resolved_name = " ".join(words[:4]).title() + " Venture"
            else:
                raise ValueError("Project name or title is required.")
        self.name = resolved_name
        self.title = resolved_name

        # Resolve idea
        resolved_idea = (self.startup_idea or self.idea or "").strip()
        if not resolved_idea:
            raise ValueError("Startup idea description is required.")
        self.startup_idea = resolved_idea
        self.idea = resolved_idea

        # Resolve target audience
        self.target_audience = (self.target_audience or self.targetAudience or "General Customers").strip()
        self.targetAudience = self.target_audience

        # Resolve status
        self.execution_status = (self.execution_status or self.status or "Ready").strip()
        self.status = self.execution_status

        # Resolve agent_outputs / blueprint
        resolved_outputs = self.agent_outputs or self.blueprint
        if not resolved_outputs:
            resolved_outputs = generate_initial_blueprint(
                title=self.name,
                idea=self.startup_idea,
                industry=self.industry,
                target_audience=self.target_audience,
                budget=self.budget,
                platform=self.platform,
            )
        self.agent_outputs = resolved_outputs
        self.blueprint = resolved_outputs

        return self


class ProjectResponse(BaseModel):
    """Response model for a startup project."""

    id: str
    name: str
    title: str
    startup_idea: str
    idea: str
    industry: str
    target_audience: str
    targetAudience: str
    platform: str
    budget: str
    created_at: str
    createdAt: str
    execution_status: str
    status: str
    agent_outputs: dict[str, Any]
    blueprint: dict[str, Any]
    is_demo: bool = False
    isDemo: bool = False

    model_config = ConfigDict(from_attributes=True)


class ProjectDeleteResponse(BaseModel):
    """Response model for deleting a project."""

    status: str = "deleted"
    id: str
    message: str = "Project deleted successfully"
