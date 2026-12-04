"""CEO Agent system prompts and message builders."""

from typing import Any
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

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
    budget = project_info.get("budget") or "Bootstrapped"

    human_content = f"""Please architect the foundational CEO blueprint for this new venture:

- VENTURE NAME: {title}
- STARTUP IDEA: {idea}
- INDUSTRY SECTOR: {industry}
- TARGET AUDIENCE: {target_audience}
- TARGET PLATFORM: {platform}
- CAPITAL BUDGET: {budget}

Provide the structured CEO blueprint matching the required schema. Ensure every field is thoroughly articulated.
"""
    return [
        SystemMessage(content=CEO_SYSTEM_PROMPT),
        HumanMessage(content=human_content),
    ]
