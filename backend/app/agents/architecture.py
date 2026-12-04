"""Software Architect Specialist Agent runner."""

from typing import Any
from app.prompts.architecture import build_architecture_messages
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    ProductDesignerBlueprint,
    SoftwareArchitectBlueprint,
)
from app.services.llm import invoke_structured_agent


def run_architecture_agent(
    project_info: dict[str, Any],
    ceo_context: CeoBlueprint | dict[str, Any] | None = None,
    product_context: ProductDesignerBlueprint | dict[str, Any] | None = None,
    client: Any | None = None,
) -> SoftwareArchitectBlueprint:
    """Execute the Software Architect Agent with upstream CEO & Product context.

    Parameters:
    - project_info: Dictionary containing name, idea, platform, industry, etc.
    - ceo_context: Output from CEO agent.
    - product_context: Output from Product Designer agent.
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.

    Returns:
    - Validated SoftwareArchitectBlueprint instance.
    """
    ceo_dict = ceo_context.model_dump() if isinstance(ceo_context, CeoBlueprint) else (ceo_context or {})
    product_dict = product_context.model_dump() if isinstance(product_context, ProductDesignerBlueprint) else (product_context or {})
    messages = build_architecture_messages(project_info, ceo_context=ceo_dict, product_context=product_dict)
    return invoke_structured_agent(
        schema=SoftwareArchitectBlueprint,
        messages=messages,
        client=client,
    )
