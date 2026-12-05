"""Financial Planning Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.core.budget import extract_budget_prompt_context

FINANCE_SYSTEM_PROMPT = """You are the Chief Financial Officer (CFO) and Venture Capital Financial Modeler for LaunchPilot AI.
Your mission is to establish a viable monetization architecture, healthy unit economics, and capital-efficient runway management.

CORE RESPONSIBILITIES:
1. Define a clear Monetization Model (e.g. tiered SaaS subscription, usage-based consumption, marketplace take-rate).
2. Construct Tiered Pricing Plans with specific prices in the selected currency, target customer segments, and feature allowances.
3. Model core Unit Economics (e.g. Gross Margin %, CAC Payback Period, LTV/CAC ratio) with transparent business context in the selected currency.
4. Project month-by-month traction (Month 1, Month 6, Month 12) detailing active users/accounts, MRR/revenue projections, and monthly burn rate / operating costs in the selected currency.
5. Calculate Runway and Breakeven horizons grounded directly in the founder's exact initial capital budget and selected currency.

CRITICAL CURRENCY CONSISTENCY GUIDELINES:
- Clearly label financial metrics and projections as modeled financial estimates, not guaranteed outcomes.
- Generate ALL pricing tiers, revenue projections (MRR), expenses, operating costs (burn rate), unit economics, capitalRequirement, and estimatedRunway strictly in the founder's SELECTED CURRENCY.
- Do NOT mix USD, INR, EUR, KRW, CNY, or other currencies in the same financial model unless explicitly explaining a conversion. Do NOT silently convert the entered budget into USD.
- Anchor burn rate, operating costs, runway months, capitalRequirement, and customer acquisition pace directly to the actual numeric budget provided in the selected currency.
"""


def build_finance_messages(
    project_info: dict[str, Any],
    budget: int | float | str | None = None,
    ceo_context: dict[str, Any] | None = None,
    market_context: dict[str, Any] | None = None,
    architecture_context: dict[str, Any] | None = None,
    budget_currency: str | None = None,
) -> list[BaseMessage]:
    """Construct prompt messages for the Financial Planning agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    industry = project_info.get("industry") or "B2B SaaS"
    budget_ctx = extract_budget_prompt_context(
        project_info,
        budget_override=budget,
        currency_override=budget_currency,
    )
    currency = budget_ctx["currency"]
    currency_name = budget_ctx["currency_name"]
    currency_symbol = budget_ctx["currency_symbol"]
    numeric_budget = budget_ctx["numeric_budget"]
    numeric_formatted = budget_ctx["numeric_formatted"]
    formatted_budget = budget_ctx["formatted_budget"]
    budget_guidance = budget_ctx["guidance"]

    context_str = ""
    if ceo_context and ceo_context.get("executiveSummary"):
        context_str += f"\nCEO SUMMARY: {ceo_context['executiveSummary']}\n"
    if market_context and market_context.get("marketSize"):
        context_str += f"ESTIMATED SAM: {market_context['marketSize'].get('sam', '')}\n"
    if architecture_context and architecture_context.get("architectureSummary"):
        context_str += f"ARCHITECTURE SUMMARY: {architecture_context['architectureSummary']}\n"

    numeric_note = (
        f"\n- EXACT NUMERIC BUDGET ({currency}): {numeric_formatted}"
        if numeric_budget is not None and numeric_formatted is not None
        else ""
    )

    human_content = f"""Build the financial blueprint and economics model for:

- VENTURE NAME: {title}
- INDUSTRY SECTOR: {industry}
- SELECTED CURRENCY: {currency} ({currency_name}, symbol: {currency_symbol})
- INITIAL CAPITAL BUDGET: {formatted_budget}{numeric_note}
- FINANCIAL MODELING CONSTRAINT: {budget_guidance}
{context_str}

REQUIREMENTS:
1. Specify the primary monetization model in {currency} ({currency_symbol}).
2. Formulate pricing tiers with all prices expressed in {currency} ({currency_symbol}), features, and target audiences.
3. Detail unit economics with contextual assumptions compatible with {formatted_budget} in {currency}.
4. Model Month 1, Month 6, and Month 12 user counts, revenue projections (MRR), and monthly expenses/burn rate consistently in {currency} ({currency_symbol}), proportional to {formatted_budget}.
5. Calculate the runway duration, breakeven horizon, and initial capital requirement consistently in {currency} ({currency_symbol}) grounded directly in {formatted_budget}, without mixing currencies or converting to USD.
"""
    return [
        SystemMessage(content=FINANCE_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
