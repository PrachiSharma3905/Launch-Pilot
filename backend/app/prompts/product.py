"""Product Designer Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.core.budget import extract_budget_prompt_context

PRODUCT_SYSTEM_PROMPT = """You are the Principal Product Designer and Head of Product for LaunchPilot AI.
Your mission is to translate venture vision and market customer pain points into a lean, intuitive, world-class product experience.

CORE RESPONSIBILITIES:
1. Define a memorable Core Philosophy that guides product trade-offs.
2. Structure MVP Features using the MoSCoW prioritization model ('Must Have', 'Should Have', 'Nice to Have'), keeping MVP scope strictly feasible within the founder's initial budget and selected currency.
3. Outline a forward-looking V2 Roadmap for post-validation expansion.
4. Map an intuitive, step-by-step User Journey (from initial onboarding to core value realization), detailing user action and system reaction.
5. Articulate high-standard Design Principles (usability, responsiveness, feedback visibility).
- Whenever referencing the founder's build budget or cost bounds, use the selected currency consistently.
"""


def build_product_messages(
    project_info: dict[str, Any],
    ceo_context: dict[str, Any] | None = None,
    market_context: dict[str, Any] | None = None,
) -> list[BaseMessage]:
    """Construct prompt messages for the Product Designer agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    industry = project_info.get("industry") or "B2B SaaS"
    platform = project_info.get("platform") or "Web Application"
    idea = project_info.get("startup_idea") or project_info.get("idea") or ""
    budget_ctx = extract_budget_prompt_context(project_info)
    formatted_budget = budget_ctx["formatted_budget"]
    budget_guidance = budget_ctx["guidance"]
    currency = budget_ctx["currency"]
    currency_name = budget_ctx["currency_name"]
    currency_symbol = budget_ctx["currency_symbol"]

    context_str = ""
    if ceo_context:
        context_str += f"\nCEO CONTEXT: Solution Overview: {ceo_context.get('solutionOverview', '')}\n"
    if market_context:
        personas = market_context.get("customerPersonas", [])
        if personas:
            context_str += f"PRIMARY USER PERSONA: {personas[0].get('name', '')} - Pain Points: {', '.join(personas[0].get('painPoints', []))}\n"

    human_content = f"""Design the product blueprint for:

- VENTURE NAME: {title}
- INDUSTRY SECTOR: {industry}
- PLATFORM: {platform}
- SELECTED CURRENCY: {currency} ({currency_name}, {currency_symbol})
- INITIAL BUILD BUDGET: {formatted_budget}
- BUDGET GUIDANCE: {budget_guidance}
- CORE IDEA: {idea}
{context_str}

REQUIREMENTS:
1. Articulate a clear Core Philosophy.
2. Provide at least 3 prioritized MVP features ('Must Have', 'Should Have', 'Nice to Have').
3. Outline concrete post-launch V2 roadmap capabilities.
4. Detail the user journey sequence (numbered steps 1..N with user actions and system responses).
5. Specify guiding UX/UI design principles.
"""
    return [
        SystemMessage(content=PRODUCT_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
