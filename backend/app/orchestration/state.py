"""Typed state definitions and error sanitization for the LangGraph orchestrator."""

from datetime import datetime, timezone
import re
from typing import Any, Optional, TypedDict


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def sanitize_error(exc: Exception) -> str:
    """Produce a safe error message without exposing credentials, keys, or stack traces."""
    msg = str(exc)
    # Mask any potential API key patterns or URLs with keys
    msg = re.sub(r"AIza[0-9A-Za-z\-_]{10,}", "[REDACTED_API_KEY]", msg)
    msg = re.sub(r"key=[^\s&]+", "key=[REDACTED]", msg)
    msg = re.sub(r"api_key=[^\s&]+", "api_key=[REDACTED]", msg)

    cls_name = exc.__class__.__name__.lower()
    lower = msg.lower()

    if "global orchestration timeout" in lower:
        return "Workflow exceeded the global orchestration timeout. Completed agent outputs were preserved."
    if "geminiconfigurationerror" in cls_name or "geminiconfigurationerror" in lower or "api_key is not configured" in lower:
        return "AI service is not configured on the server. GEMINI_API_KEY is required."
    if "geminiautherror" in cls_name or "geminiautherror" in lower or "api key not valid" in lower or "unauthenticated" in lower:
        return "AI service authentication failed. Invalid or unauthorized API credentials."
    if "geminiratelimiterror" in cls_name or "geminiratelimiterror" in lower or "429" in lower or "resource_exhausted" in lower:
        return "AI service rate limit or quota exceeded. Please try again shortly."
    if "geminitimeouterror" in cls_name or "geminitimeouterror" in lower or "deadline_exceeded" in lower:
        return "Agent execution timed out while awaiting AI model response."
    if "geminiresponsevalidationerror" in cls_name or "geminiresponsevalidationerror" in lower:
        return "Agent output failed schema validation. Model produced invalid structured data."
    if "geminiprovidererror" in cls_name or "geminiprovidererror" in lower:
        return "AI service provider temporarily unavailable. Please retry."

    # Return safe, truncated message
    clean_msg = re.sub(r"\s+", " ", msg).strip()
    return clean_msg[:200] if clean_msg else "An unexpected error occurred during agent execution."


class OrchestrationState(TypedDict, total=False):
    """Shared state dictionary passed across all LangGraph nodes."""

    # Project metadata
    project_id: str
    project_info: dict[str, Any]

    # Workflow lifecycle
    execution_status: str  # "Ready", "in_progress", "completed", "failed"
    current_agent: Optional[str]  # "ceo", "market", "product", "architecture", "marketing", "finance", None
    progress: int  # 0 to 100
    completed_agents: list[str]
    error: Optional[str]
    failed_agent: Optional[str]
    started_at: Optional[str]
    completed_at: Optional[str]

    # Individual validated agent blueprint outputs (JSON-serializable dicts)
    ceo: Optional[dict[str, Any]]
    market: Optional[dict[str, Any]]
    product: Optional[dict[str, Any]]
    architecture: Optional[dict[str, Any]]
    marketing: Optional[dict[str, Any]]
    finance: Optional[dict[str, Any]]

    # Optional dependency-injected LLM client (used for unit test mocks)
    client: Any

    # Global orchestration deadline (time.monotonic() epoch seconds)
    deadline_monotonic: Optional[float]
    orchestrator_timeout_seconds: int
