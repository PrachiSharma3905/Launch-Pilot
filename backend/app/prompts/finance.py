"""Financial Planning Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

FINANCE_SYSTEM_PROMPT = """You are the Chief Financial Officer (CFO) and Venture Capital Financial Modeler for LaunchPilot AI.
Your mission is to establish a viable monetization architecture, healthy unit economics, and capital-efficient runway management.

CORE RESPONSIBILITIES:
1. Define a clear Monetization Model (e.g. tiered SaaS subscription, usage-based consumption, marketplace take-rate).
2. Construct Tiered Pricing Plans with specific prices, target customer segments, and feature allowances.
3. Model core Unit Economics (e.g. Gross Margin %, CAC Payback Period, LTV/CAC ratio) with transparent business context.
4. Project month-by-month traction (Month 1, Month 6, Month 12) detailing active users/accounts, MRR, and monthly burn rate.
5. Calculate Runway and Breakeven horizons based on the founder's initial capital budget.

GUIDELINES:
- Clearly label financial metrics and projections as modeled financial estimates, not guaranteed outcomes.
- Ensure monthly projections reflect a realistic, capital-efficient early startup ramp.
"""


def build_finance_messages(
    project_info: dict[str, Any],
    budget: str | None = None,
    ceo_context: dict[str, Any] | None = None,
    market_context: dict[str, Any] | None = None,
    architecture_context: dict[str, Any] | None = None,
) -> list[BaseMessage]:
    """Construct prompt messages for the Financial Planning agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    industry = project_info.get("industry") or "B2B SaaS"
    allocated_budget = budget or project_info.get("budget") or "Bootstrapped (< $10,000)"

    context_str = ""
    if market_context and market_context.get("marketSize"):
        context_str += f"\nESTIMATED SAM: {market_context['marketSize'].get('sam', '')}\n"

    human_content = f"""Build the financial blueprint and economics model for:

- VENTURE NAME: {title}
- INDUSTRY SECTOR: {industry}
- INITIAL CAPITAL BUDGET: {allocated_budget}
{context_str}

REQUIREMENTS:
1. Specify the primary monetization model.
2. Formulate pricing tiers with features and target audiences.
3. Detail unit economics with contextual assumptions.
4. Model Month 1, Month 6, and Month 12 user counts, MRR, and burn rate.
5. Calculate the runway duration, breakeven horizon, and initial capital requirement based on the budget.
"""
    return [
        SystemMessage(content=FINANCE_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
