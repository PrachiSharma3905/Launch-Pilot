"""LangGraph sequential multi-agent orchestration graph."""

import logging
import time
from typing import Any, Literal
from langgraph.graph import StateGraph, START, END

from app.agents import (
    run_ceo_agent,
    run_market_agent,
    run_product_agent,
    run_architecture_agent,
    run_marketing_agent,
    run_finance_agent,
)
from app.orchestration.state import OrchestrationState, sanitize_error, utc_now_iso
from app.schemas.agent_blueprints import (
    CeoBlueprint,
    MarketResearchBlueprint,
    ProductDesignerBlueprint,
    SoftwareArchitectBlueprint,
    MarketingBlueprint,
    FinanceBlueprint,
)

logger = logging.getLogger(__name__)


def _check_global_timeout(state: OrchestrationState, agent_key: str) -> dict[str, Any] | None:
    """Return a failure update if the global orchestrator deadline has expired."""
    deadline = state.get("deadline_monotonic")
    if deadline is not None and time.monotonic() >= deadline:
        timeout_sec = state.get("orchestrator_timeout_seconds") or 600
        logger.error(
            "Global orchestration timeout (%ss) exceeded before %s agent for project %s",
            timeout_sec,
            agent_key,
            state.get("project_id"),
        )
        return {
            "error": f"Workflow exceeded global orchestration timeout ({timeout_sec}s).",
            "failed_agent": agent_key,
            "execution_status": "failed",
            "current_agent": agent_key,
            "completed_at": utc_now_iso(),
        }
    return None


# ==========================================
# 1. Node Implementations
# ==========================================

def ceo_node(state: OrchestrationState) -> dict[str, Any]:
    """Execute CEO agent and validate CeoBlueprint output."""
    if state.get("error"):
        return {}

    completed = list(state.get("completed_agents", []))
    if state.get("ceo"):
        # Re-use existing valid output on retry without calling external API
        completed_set = sorted(list(set(completed + ["ceo"])))
        return {
            "completed_agents": completed_set,
            "progress": 16,
            "current_agent": "market",
            "execution_status": "in_progress",
        }

    timeout_failure = _check_global_timeout(state, "ceo")
    if timeout_failure is not None:
        return timeout_failure

    project_info = state.get("project_info", {})
    client = state.get("client")

    try:
        ceo_output: CeoBlueprint = run_ceo_agent(project_info, client=client)
        # Explicit Pydantic validation guarantee
        validated = CeoBlueprint.model_validate(ceo_output)
        completed_set = sorted(list(set(completed + ["ceo"])))

        return {
            "ceo": validated.model_dump(),
            "completed_agents": completed_set,
            "progress": 16,
            "current_agent": "market",
            "execution_status": "in_progress",
        }
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("CEO agent failed for project %s: %s", state.get("project_id"), exc)
        return {
            "error": safe_err,
            "failed_agent": "ceo",
            "execution_status": "failed",
            "current_agent": "ceo",
            "completed_at": utc_now_iso(),
        }


def market_node(state: OrchestrationState) -> dict[str, Any]:
    """Execute Market Research agent with upstream CEO context."""
    if state.get("error"):
        return {}

    completed = list(state.get("completed_agents", []))
    if state.get("market"):
        completed_set = sorted(list(set(completed + ["market"])))
        return {
            "completed_agents": completed_set,
            "progress": 33,
            "current_agent": "product",
            "execution_status": "in_progress",
        }

    timeout_failure = _check_global_timeout(state, "market")
    if timeout_failure is not None:
        return timeout_failure

    project_info = state.get("project_info", {})
    client = state.get("client")
    ceo_context = state.get("ceo")

    try:
        market_output: MarketResearchBlueprint = run_market_agent(
            project_info,
            ceo_context=ceo_context,
            client=client,
        )
        validated = MarketResearchBlueprint.model_validate(market_output)
        completed_set = sorted(list(set(completed + ["market"])))

        return {
            "market": validated.model_dump(),
            "completed_agents": completed_set,
            "progress": 33,
            "current_agent": "product",
            "execution_status": "in_progress",
        }
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("Market agent failed for project %s: %s", state.get("project_id"), exc)
        return {
            "error": safe_err,
            "failed_agent": "market",
            "execution_status": "failed",
            "current_agent": "market",
            "completed_at": utc_now_iso(),
        }


def product_node(state: OrchestrationState) -> dict[str, Any]:
    """Execute Product Designer agent with upstream CEO & Market context."""
    if state.get("error"):
        return {}

    completed = list(state.get("completed_agents", []))
    if state.get("product"):
        completed_set = sorted(list(set(completed + ["product"])))
        return {
            "completed_agents": completed_set,
            "progress": 50,
            "current_agent": "architecture",
            "execution_status": "in_progress",
        }

    timeout_failure = _check_global_timeout(state, "product")
    if timeout_failure is not None:
        return timeout_failure

    project_info = state.get("project_info", {})
    client = state.get("client")
    ceo_context = state.get("ceo")
    market_context = state.get("market")

    try:
        product_output: ProductDesignerBlueprint = run_product_agent(
            project_info,
            ceo_context=ceo_context,
            market_context=market_context,
            client=client,
        )
        validated = ProductDesignerBlueprint.model_validate(product_output)
        completed_set = sorted(list(set(completed + ["product"])))

        return {
            "product": validated.model_dump(),
            "completed_agents": completed_set,
            "progress": 50,
            "current_agent": "architecture",
            "execution_status": "in_progress",
        }
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("Product agent failed for project %s: %s", state.get("project_id"), exc)
        return {
            "error": safe_err,
            "failed_agent": "product",
            "execution_status": "failed",
            "current_agent": "product",
            "completed_at": utc_now_iso(),
        }


def architecture_node(state: OrchestrationState) -> dict[str, Any]:
    """Execute Software Architect agent with upstream CEO & Product context."""
    if state.get("error"):
        return {}

    completed = list(state.get("completed_agents", []))
    if state.get("architecture"):
        completed_set = sorted(list(set(completed + ["architecture"])))
        return {
            "completed_agents": completed_set,
            "progress": 66,
            "current_agent": "marketing",
            "execution_status": "in_progress",
        }

    timeout_failure = _check_global_timeout(state, "architecture")
    if timeout_failure is not None:
        return timeout_failure

    project_info = state.get("project_info", {})
    client = state.get("client")
    ceo_context = state.get("ceo")
    product_context = state.get("product")

    try:
        arch_output: SoftwareArchitectBlueprint = run_architecture_agent(
            project_info,
            ceo_context=ceo_context,
            product_context=product_context,
            client=client,
        )
        validated = SoftwareArchitectBlueprint.model_validate(arch_output)
        completed_set = sorted(list(set(completed + ["architecture"])))

        return {
            "architecture": validated.model_dump(),
            "completed_agents": completed_set,
            "progress": 66,
            "current_agent": "marketing",
            "execution_status": "in_progress",
        }
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("Architecture agent failed for project %s: %s", state.get("project_id"), exc)
        return {
            "error": safe_err,
            "failed_agent": "architecture",
            "execution_status": "failed",
            "current_agent": "architecture",
            "completed_at": utc_now_iso(),
        }


def marketing_node(state: OrchestrationState) -> dict[str, Any]:
    """Execute Marketing agent with upstream CEO, Market & Product context."""
    if state.get("error"):
        return {}

    completed = list(state.get("completed_agents", []))
    if state.get("marketing"):
        completed_set = sorted(list(set(completed + ["marketing"])))
        return {
            "completed_agents": completed_set,
            "progress": 83,
            "current_agent": "finance",
            "execution_status": "in_progress",
        }

    timeout_failure = _check_global_timeout(state, "marketing")
    if timeout_failure is not None:
        return timeout_failure

    project_info = state.get("project_info", {})
    client = state.get("client")
    ceo_context = state.get("ceo")
    market_context = state.get("market")
    product_context = state.get("product")

    try:
        mkt_output: MarketingBlueprint = run_marketing_agent(
            project_info,
            ceo_context=ceo_context,
            market_context=market_context,
            product_context=product_context,
            client=client,
        )
        validated = MarketingBlueprint.model_validate(mkt_output)
        completed_set = sorted(list(set(completed + ["marketing"])))

        return {
            "marketing": validated.model_dump(),
            "completed_agents": completed_set,
            "progress": 83,
            "current_agent": "finance",
            "execution_status": "in_progress",
        }
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("Marketing agent failed for project %s: %s", state.get("project_id"), exc)
        return {
            "error": safe_err,
            "failed_agent": "marketing",
            "execution_status": "failed",
            "current_agent": "marketing",
            "completed_at": utc_now_iso(),
        }


def finance_node(state: OrchestrationState) -> dict[str, Any]:
    """Execute Financial Planning agent with upstream context and budget constraints."""
    if state.get("error"):
        return {}

    completed = list(state.get("completed_agents", []))
    if state.get("finance"):
        completed_set = sorted(list(set(completed + ["finance"])))
        return {
            "completed_agents": completed_set,
            "progress": 100,
            "current_agent": None,
            "execution_status": "completed",
        }

    timeout_failure = _check_global_timeout(state, "finance")
    if timeout_failure is not None:
        return timeout_failure

    project_info = state.get("project_info", {})
    client = state.get("client")
    ceo_context = state.get("ceo")
    market_context = state.get("market")
    architecture_context = state.get("architecture")
    budget = project_info.get("budget_amount") or project_info.get("budget")
    budget_currency = (
        project_info.get("budget_currency")
        or project_info.get("budgetCurrency")
        or "USD"
    )

    try:
        fin_output: FinanceBlueprint = run_finance_agent(
            project_info,
            budget=budget,
            ceo_context=ceo_context,
            market_context=market_context,
            architecture_context=architecture_context,
            client=client,
            budget_currency=budget_currency,
        )
        validated = FinanceBlueprint.model_validate(fin_output)
        completed_set = sorted(list(set(completed + ["finance"])))

        return {
            "finance": validated.model_dump(),
            "completed_agents": completed_set,
            "progress": 100,
            "current_agent": None,
            "execution_status": "completed",
            "completed_at": utc_now_iso(),
        }
    except Exception as exc:
        safe_err = sanitize_error(exc)
        logger.error("Finance agent failed for project %s: %s", state.get("project_id"), exc)
        return {
            "error": safe_err,
            "failed_agent": "finance",
            "execution_status": "failed",
            "current_agent": "finance",
            "completed_at": utc_now_iso(),
        }


# ==========================================
# 2. Routing Decision Function
# ==========================================

def route_step(state: OrchestrationState) -> Literal["continue", "failed"]:
    """Determine whether to proceed to the next agent or halt at failure."""
    if state.get("error") or state.get("execution_status") == "failed":
        return "failed"
    return "continue"


# ==========================================
# 3. Graph Assembly & Compilation
# ==========================================

def build_orchestration_graph():
    """Build and compile the sequential 6-agent LangGraph state graph."""
    graph = StateGraph(OrchestrationState)

    # Register specialist nodes
    graph.add_node("ceo", ceo_node)
    graph.add_node("market", market_node)
    graph.add_node("product", product_node)
    graph.add_node("architecture", architecture_node)
    graph.add_node("marketing", marketing_node)
    graph.add_node("finance", finance_node)

    # Initial entrypoint
    graph.add_edge(START, "ceo")

    # Conditional step edges with immediate failure routing to END
    graph.add_conditional_edges("ceo", route_step, {"continue": "market", "failed": END})
    graph.add_conditional_edges("market", route_step, {"continue": "product", "failed": END})
    graph.add_conditional_edges("product", route_step, {"continue": "architecture", "failed": END})
    graph.add_conditional_edges("architecture", route_step, {"continue": "marketing", "failed": END})
    graph.add_conditional_edges("marketing", route_step, {"continue": "finance", "failed": END})
    graph.add_edge("finance", END)

    return graph.compile()
