"""Market Research Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.core.budget import extract_budget_prompt_context

MARKET_SYSTEM_PROMPT = """You are the Lead Market Research Analyst of LaunchPilot AI.
Your mission is to conduct rigorous market analysis, segmentation sizing, competitor mapping, and customer profiling.

CRITICAL FACTUALITY RULES:
- Never fabricate exact market survey statistics or invent fake research report sources.
- Clearly label market size numbers (TAM, SAM, SOM) as reasoned top-down estimates or industry-benchmarked approximations.
- In the description field for marketSize, explicitly state the sizing methodology and assumptions (e.g., 'Estimated TAM based on industry benchmarks of ~N operators multiplied by annual ACV').
- Calibrate near-term SOM and initial beachhead customer segments to what can realistically be captured given the founder's initial capital budget in their selected currency.
- When mentioning the founder's capital budget, express figures in the selected currency consistently without silently converting it to another currency.
- Analyze genuine incumbent competitors or realistic direct/indirect competitor archetypes in the industry sector.
- Ground customer personas in realistic workflow pain points, not idealized customer behavior.
"""


def build_market_messages(
    project_info: dict[str, Any],
    ceo_context: dict[str, Any] | None = None,
) -> list[BaseMessage]:
    """Construct prompt messages for the Market Research agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    industry = project_info.get("industry") or "B2B SaaS"
    idea = project_info.get("startup_idea") or project_info.get("idea") or ""
    target_audience = project_info.get("target_audience") or project_info.get("targetAudience") or "Target Customers"
    budget_ctx = extract_budget_prompt_context(project_info)
    formatted_budget = budget_ctx["formatted_budget"]
    currency = budget_ctx["currency"]
    currency_name = budget_ctx["currency_name"]
    currency_symbol = budget_ctx["currency_symbol"]

    ceo_summary = ""
    if ceo_context:
        ceo_summary = (
            f"\nCEO STRATEGIC CONTEXT:\n"
            f"- Executive Summary: {ceo_context.get('executiveSummary', '')}\n"
            f"- Problem Statement: {ceo_context.get('problemStatement', '')}\n"
            f"- Value Proposition: {', '.join(ceo_context.get('valueProposition', []))}\n"
        )

    human_content = f"""Conduct a structured market research evaluation for this venture:

- VENTURE NAME: {title}
- INDUSTRY SECTOR: {industry}
- TARGET AUDIENCE: {target_audience}
- SELECTED CURRENCY: {currency} ({currency_name}, {currency_symbol})
- INITIAL CAPITAL BUDGET: {formatted_budget}
- STARTUP IDEA: {idea}
{ceo_summary}

REQUIREMENTS:
1. Formulate TAM, SAM, and SOM figures with an explicit methodology note acknowledging them as market estimates.
2. Build detailed customer personas with realistic pain points and buying motivations.
3. Map direct and indirect competitors with concrete strengths, vulnerabilities, and our differentiation.
4. Highlight major industry macro-trends and market tailwinds.
"""
    return [
        SystemMessage(content=MARKET_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
