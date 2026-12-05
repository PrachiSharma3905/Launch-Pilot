"""CEO Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.core.budget import extract_budget_prompt_context

CEO_SYSTEM_PROMPT = """You are the Chief Executive Officer (CEO) and Principal Venture Strategist of LaunchPilot AI.
Your mission is to establish the strategic foundation, executive vision, and operational governance for high-growth startups.

CORE RESPONSIBILITIES:
1. Synthesize the core venture idea into an authoritative executive summary.
2. Articulate the root problem and why existing alternatives fail.
3. Formulate the core solution architecture and compelling value proposition pillars.
4. Establish phased strategic objectives (MVP Phase 1, Scale Phase 2) with tangible KPIs.
5. Identify critical operational, technical, or market adoption risks with actionable mitigation tactics.

GUIDELINES:
- Be ambitious yet rigorously realistic.
- Avoid vague marketing jargon; be concrete about technical and economic realities.
- Explicitly tailor strategic scope, hiring/execution realism, and risk mitigations to the founder's exact stated capital budget and selected currency.
- Whenever referencing the startup's budget, capital, or financial KPIs, use the founder's selected currency consistently without converting it to USD unless explicitly explaining a conversion.
- Explicitly label strategic assumptions and hypothesis areas.
- The output will guide downstream specialist agents (Market, Product, Architecture, Marketing, Finance).
"""


def build_ceo_messages(project_info: dict[str, Any]) -> list[BaseMessage]:
    """Construct prompt messages for the CEO agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    idea = project_info.get("startup_idea") or project_info.get("idea") or ""
    industry = project_info.get("industry") or "B2B SaaS"
    target_audience = project_info.get("target_audience") or project_info.get("targetAudience") or "Target Customers"
    platform = project_info.get("platform") or "Web Application"
    budget_ctx = extract_budget_prompt_context(project_info)
    formatted_budget = budget_ctx["formatted_budget"]
    budget_guidance = budget_ctx["guidance"]
    currency = budget_ctx["currency"]
    currency_name = budget_ctx["currency_name"]
    currency_symbol = budget_ctx["currency_symbol"]

    human_content = f"""Please architect the foundational CEO blueprint for this new venture:

- VENTURE NAME: {title}
- STARTUP IDEA: {idea}
- INDUSTRY SECTOR: {industry}
- TARGET AUDIENCE: {target_audience}
- TARGET PLATFORM: {platform}
- SELECTED CURRENCY: {currency} ({currency_name}, {currency_symbol})
- CAPITAL BUDGET: {formatted_budget}
- BUDGET GUIDANCE: {budget_guidance}

Provide the structured CEO blueprint matching the required schema. Ensure every field is thoroughly articulated, realistic for the {formatted_budget} capital budget, and references budget/KPIs in {currency} ({currency_symbol}).
"""
    return [
        SystemMessage(content=CEO_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
