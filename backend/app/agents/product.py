"""Product Designer Specialist Agent runner."""

from typing import Any
from app.prompts.product import build_product_messages
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    MarketResearchBlueprint,
    ProductDesignerBlueprint,
)
from app.services.llm import invoke_structured_agent


def run_product_agent(
    project_info: dict[str, Any],
    ceo_context: CeoBlueprint | dict[str, Any] | None = None,
    market_context: MarketResearchBlueprint | dict[str, Any] | None = None,
    client: Any | None = None,
) -> ProductDesignerBlueprint:
    """Execute the Product Designer Agent with upstream CEO & Market context.

    Parameters:
    - project_info: Dictionary containing name, idea, platform, etc.
    - ceo_context: Output from CEO agent.
    - market_context: Output from Market Research agent.
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.

    Returns:
    - Validated ProductDesignerBlueprint instance.
    """
    ceo_dict = ceo_context.model_dump() if isinstance(ceo_context, CeoBlueprint) else (ceo_context or {})
    market_dict = market_context.model_dump() if isinstance(market_context, MarketResearchBlueprint) else (market_context or {})
    messages = build_product_messages(project_info, ceo_context=ceo_dict, market_context=market_dict)
    return invoke_structured_agent(
        schema=ProductDesignerBlueprint,
        messages=messages,
        client=client,
    )
