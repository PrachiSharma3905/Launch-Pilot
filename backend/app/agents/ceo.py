"""CEO Specialist Agent runner."""

from typing import Any
from app.prompts.ceo import build_ceo_messages
from app.schemas.agent_blueprints import CeoBlueprint
from app.services.llm import invoke_structured_agent


def run_ceo_agent(
    project_info: dict[str, Any],
    client: Any | None = None,
) -> CeoBlueprint:
    """Execute the CEO Agent to produce the foundational venture strategy.

    Parameters:
    - project_info: Dictionary containing name/title, idea, industry, audience, etc.
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.

    Returns:
    - Validated CeoBlueprint instance.
    """
    messages = build_ceo_messages(project_info)
    return invoke_structured_agent(
        schema=CeoBlueprint,
        messages=messages,
        client=client,
    )
