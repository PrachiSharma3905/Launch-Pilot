"""Marketing Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.core.budget import extract_budget_prompt_context

MARKETING_SYSTEM_PROMPT = """You are the Chief Marketing Officer (CMO) and Growth Architect of LaunchPilot AI.
Your mission is to craft a compelling market positioning, repeatable go-to-market distribution, and high-efficiency acquisition channels.

CORE RESPONSIBILITIES:
1. Craft an unequivocal Positioning Statement using the standard framework: 'For [audience], [venture] is the [category] that [key benefit] unlike [alternatives]'.
2. Formulate a pragmatic Go-to-Market Distribution Strategy tailored to the venture's target industry and capital budget in the selected currency.
3. Define specific Customer Acquisition Channels with tactical playbooks, estimated CAC targets (in the selected currency), and rollout timeframes realistic for the available budget.
4. Schedule phased Launch Milestones (Week 1 through Week 4+) with concrete activities and tangible deliverables.
5. Engineer virality and Content Growth Loops that compound user acquisition organically.

GUIDELINES:
- Clearly label CAC targets as initial growth estimates and benchmark assumptions.
- Match channel spend, CAC targets, and budget mentions strictly to the founder's selected currency without converting to USD or mixing currencies.
"""


def build_marketing_messages(
    project_info: dict[str, Any],
    ceo_context: dict[str, Any] | None = None,
    market_context: dict[str, Any] | None = None,
    product_context: dict[str, Any] | None = None,
) -> list[BaseMessage]:
    """Construct prompt messages for the Marketing agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    target_audience = project_info.get("target_audience") or project_info.get("targetAudience") or "Target Customers"
    industry = project_info.get("industry") or "B2B SaaS"
    budget_ctx = extract_budget_prompt_context(project_info)
    formatted_budget = budget_ctx["formatted_budget"]
    budget_guidance = budget_ctx["guidance"]
    currency = budget_ctx["currency"]
    currency_name = budget_ctx["currency_name"]
    currency_symbol = budget_ctx["currency_symbol"]

    context_str = ""
    if ceo_context:
        context_str += f"\nVALUE PROPOSITION: {', '.join(ceo_context.get('valueProposition', []))}\n"
    if market_context:
        diffs = [c.get("ourDifferentiator", "") for c in market_context.get("competitors", []) if c.get("ourDifferentiator")]
        if diffs:
            context_str += f"COMPETITIVE DIFFERENTIATION: {'; '.join(diffs[:2])}\n"

    human_content = f"""Develop the growth and go-to-market blueprint for:

- VENTURE NAME: {title}
- TARGET AUDIENCE: {target_audience}
- INDUSTRY SECTOR: {industry}
- SELECTED CURRENCY: {currency} ({currency_name}, {currency_symbol})
- TOTAL LAUNCH BUDGET: {formatted_budget}
- BUDGET GUIDANCE: {budget_guidance}
{context_str}

REQUIREMENTS:
1. Deliver a crisp positioning statement.
2. Outline the overall go-to-market distribution model.
3. Specify prioritized acquisition channels with estimated CAC targets expressed in {currency} ({currency_symbol}) and timeframes.
4. Establish staged launch milestones with explicit weekly deliverables.
5. Design organic content and growth loops.
"""
    return [
        SystemMessage(content=MARKETING_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
