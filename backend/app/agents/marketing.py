"""Marketing Specialist Agent runner."""

from typing import Any
from app.prompts.marketing import build_marketing_messages
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    MarketResearchBlueprint,
    ProductDesignerBlueprint,
    MarketingBlueprint,
)
from app.services.llm import invoke_structured_agent


def run_marketing_agent(
    project_info: dict[str, Any],
    ceo_context: CeoBlueprint | dict[str, Any] | None = None,
    market_context: MarketResearchBlueprint | dict[str, Any] | None = None,
    product_context: ProductDesignerBlueprint | dict[str, Any] | None = None,
    client: Any | None = None,
) -> MarketingBlueprint:
    """Execute the Marketing Agent with upstream CEO, Market, and Product context.

    Parameters:
    - project_info: Dictionary containing name, audience, industry, etc.
    - ceo_context: Output from CEO agent.
    - market_context: Output from Market Research agent.
    - product_context: Output from Product Designer agent.
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.

    Returns:
    - Validated MarketingBlueprint instance.
    """
    ceo_dict = ceo_context.model_dump() if isinstance(ceo_context, CeoBlueprint) else (ceo_context or {})
    market_dict = market_context.model_dump() if isinstance(market_context, MarketResearchBlueprint) else (market_context or {})
    product_dict = product_context.model_dump() if isinstance(product_context, ProductDesignerBlueprint) else (product_context or {})
    messages = build_marketing_messages(
        project_info,
        ceo_context=ceo_dict,
        market_context=market_dict,
        product_context=product_dict,
    )
    return invoke_structured_agent(
        schema=MarketingBlueprint,
        messages=messages,
        client=client,
    )
