"""Market Research Specialist Agent runner."""

from typing import Any
from app.prompts.market import build_market_messages
from app.schemas.agent_blueprints import CeoBlueprint, MarketResearchBlueprint
from app.services.llm import invoke_structured_agent


def run_market_agent(
    project_info: dict[str, Any],
    ceo_context: CeoBlueprint | dict[str, Any] | None = None,
    client: Any | None = None,
) -> MarketResearchBlueprint:
    """Execute the Market Research Agent with upstream CEO context.

    Parameters:
    - project_info: Dictionary containing name, idea, industry, audience, etc.
    - ceo_context: Output from CEO agent (CeoBlueprint or dict).
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.

    Returns:
    - Validated MarketResearchBlueprint instance.
    """
    ceo_dict = ceo_context.model_dump() if isinstance(ceo_context, CeoBlueprint) else (ceo_context or {})
    messages = build_market_messages(project_info, ceo_context=ceo_dict)
    return invoke_structured_agent(
        schema=MarketResearchBlueprint,
        messages=messages,
        client=client,
    )
