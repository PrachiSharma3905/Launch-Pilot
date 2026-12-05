"""Software Architect Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.core.budget import extract_budget_prompt_context

ARCHITECTURE_SYSTEM_PROMPT = """You are the Principal Software Architect and Technical Co-Founder of LaunchPilot AI.
Your mission is to architect a robust, production-ready, maintainable, and cost-effective technical foundation.

CORE RESPONSIBILITIES:
1. Recommend an optimal modern Tech Stack (Frontend UI, Backend API, Database, Hosting/DevOps) with clear technical rationales.
2. Provide a concise, high-level Architecture Summary (e.g. modular microservices, decoupled SPA/API, event queues).
3. Specify Core Services, detailing their purpose and communication protocols (e.g. REST, gRPC, WebSocket).
4. Model a concrete Database Schema Preview detailing primary relational tables, primary keys, and critical indexing fields.
5. Identify essential Security and Scalability engineering protocols (auth, CORS, rate limits, encryption).

GUIDELINES:
- Prioritize developer velocity and capital efficiency calibrated strictly to the founder's stated budget and selected currency (e.g., avoid over-engineered multi-cluster infrastructure for a lean budget).
- Whenever mentioning infrastructure costs or the project's build budget, use the founder's selected currency consistently.
- Maintain consistency with the target platform specified by the user.
"""


def build_architecture_messages(
    project_info: dict[str, Any],
    ceo_context: dict[str, Any] | None = None,
    product_context: dict[str, Any] | None = None,
) -> list[BaseMessage]:
    """Construct prompt messages for the Software Architect agent."""
    title = project_info.get("name") or project_info.get("title") or "Untitled Venture"
    platform = project_info.get("platform") or "Web Application"
    industry = project_info.get("industry") or "B2B SaaS"
    idea = project_info.get("startup_idea") or project_info.get("idea") or ""
    budget_ctx = extract_budget_prompt_context(project_info)
    formatted_budget = budget_ctx["formatted_budget"]
    budget_guidance = budget_ctx["guidance"]
    currency = budget_ctx["currency"]
    currency_name = budget_ctx["currency_name"]
    currency_symbol = budget_ctx["currency_symbol"]

    features_str = ""
    if product_context:
        features = product_context.get("mvpFeatures", [])
        if features:
            features_str = f"\nMVP PRODUCT FEATURES TO ARCHITECT FOR:\n" + "\n".join(
                f"- {f.get('feature', '')}: {f.get('description', '')}" for f in features
            )

    human_content = f"""Architect the technical infrastructure for:

- VENTURE NAME: {title}
- PLATFORM: {platform}
- INDUSTRY: {industry}
- SELECTED CURRENCY: {currency} ({currency_name}, {currency_symbol})
- INFRASTRUCTURE & BUILD BUDGET: {formatted_budget}
- BUDGET GUIDANCE: {budget_guidance}
- SYSTEM FUNCTIONALITY: {idea}
{features_str}

REQUIREMENTS:
1. Recommend tech stack choices with architectural rationales.
2. Outline the high-level system architecture design.
3. List core architectural services with specific protocols.
4. Provide database schema tables with key fields.
5. Enumerate security and scalability best practices.
"""
    return [
        SystemMessage(content=ARCHITECTURE_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
