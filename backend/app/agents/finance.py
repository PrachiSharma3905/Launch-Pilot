"""Financial Planning Specialist Agent runner."""

from typing import Any
from app.prompts.finance import build_finance_messages
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    MarketResearchBlueprint,
    SoftwareArchitectBlueprint,
    FinanceBlueprint,
)
from app.services.llm import invoke_structured_agent


def run_finance_agent(
    project_info: dict[str, Any],
    budget: int | float | str | None = None,
    ceo_context: CeoBlueprint | dict[str, Any] | None = None,
    market_context: MarketResearchBlueprint | dict[str, Any] | None = None,
    architecture_context: SoftwareArchitectBlueprint | dict[str, Any] | None = None,
    client: Any | None = None,
    budget_currency: str | None = None,
) -> FinanceBlueprint:
    """Execute the Financial Planning Agent with upstream context and budget constraints.

    Parameters:
    - project_info: Dictionary containing venture name, industry, etc.
    - budget: Custom initial capital budget (numeric amount or string).
    - ceo_context: Output from CEO agent.
    - market_context: Output from Market Research agent.
    - architecture_context: Output from Software Architect agent.
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.
    - budget_currency: Optional ISO 4217 currency code override.

    Returns:
    - Validated FinanceBlueprint instance.
    """
    ceo_dict = ceo_context.model_dump() if isinstance(ceo_context, CeoBlueprint) else (ceo_context or {})
    market_dict = market_context.model_dump() if isinstance(market_context, MarketResearchBlueprint) else (market_context or {})
    arch_dict = architecture_context.model_dump() if isinstance(architecture_context, SoftwareArchitectBlueprint) else (architecture_context or {})
    messages = build_finance_messages(
        project_info,
        budget=budget,
        ceo_context=ceo_dict,
        market_context=market_dict,
        architecture_context=arch_dict,
        budget_currency=budget_currency,
    )
    return invoke_structured_agent(
        schema=FinanceBlueprint,
        messages=messages,
        client=client,
    )
