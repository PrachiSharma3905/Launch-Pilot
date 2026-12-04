"""Gemini LLM Service Layer.

Provides structured LLM output generation using ChatGoogleGenerativeAI
with server-side credential management, bounded retries, explicit error
handling, and zero data fabrication on failure.
"""

import logging
import re
import time
from typing import Any, TypeVar
from pydantic import BaseModel, ValidationError

from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import get_settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


# ==========================================
# Custom Exception Hierarchy
# ==========================================

class GeminiServiceError(Exception):
    """Base exception for all Gemini service operations."""


class GeminiConfigurationError(GeminiServiceError):
    """Raised when GEMINI_API_KEY is missing or invalidly configured."""


class GeminiAuthError(GeminiServiceError):
    """Raised when authentication against Google Gemini fails."""


class GeminiRateLimitError(GeminiServiceError):
    """Raised when Gemini quota or rate limits are exceeded (HTTP 429)."""


class GeminiTimeoutError(GeminiServiceError):
    """Raised when Gemini request exceeds the configured timeout."""


class GeminiResponseValidationError(GeminiServiceError):
    """Raised when the model response does not conform to the expected schema."""


class GeminiProviderError(GeminiServiceError):
    """Raised when Google Gemini returns an unrecoverable 5xx or provider error."""


# ==========================================
# Client Factory
# ==========================================

def get_gemini_client(
    api_key: str | None = None,
    model: str | None = None,
    timeout_seconds: float | None = None,
    temperature: float = 0.2,
) -> ChatGoogleGenerativeAI:
    """Create a configured ChatGoogleGenerativeAI client.

    Validates that a valid API key exists server-side before instantiation.
    Never exposes the raw API key in logs or exceptions.
    """
    settings = get_settings()
    key = api_key if api_key is not None else settings.gemini_api_key

    # If cached settings has an empty key, check environment and refresh cached settings
    if not key or not key.strip():
        import os
        env_key = os.getenv("GEMINI_API_KEY", "")
        if env_key and env_key.strip():
            key = env_key
        else:
            get_settings.cache_clear()
            fresh_settings = get_settings()
            key = fresh_settings.gemini_api_key

    if not key or not key.strip() or key.strip() == "your_gemini_api_key_here":
        raise GeminiConfigurationError(
            "GEMINI_API_KEY is not configured on the server. "
            "Set a valid GEMINI_API_KEY in backend/.env to execute live AI agents."
        )

    model_name = model or settings.gemini_model or "gemini-3.8-flash"
    timeout = timeout_seconds or float(settings.agent_timeout_seconds)

    try:
        return ChatGoogleGenerativeAI(
            model=model_name,
            api_key=key.strip(),
            temperature=temperature,
            timeout=timeout,
            max_retries=0,  # We manage bounded retries explicitly with typed classification
        )
    except Exception as exc:
        raise GeminiConfigurationError(f"Failed to initialize Gemini client: {exc}") from exc


# ==========================================
# Error Classification Helper
# ==========================================

def _classify_and_raise_error(exc: Exception, attempt: int, max_retries: int) -> None:
    """Classify external Gemini exceptions into typed service exceptions."""
    err_str = str(exc).lower()

    # 1. Authentication / Invalid API Key
    if any(k in err_str for k in ["api_key_invalid", "api key not valid", "unauthenticated", "invalid argument", "permission_denied"]):
        raise GeminiAuthError(
            "Google Gemini authentication failed: invalid or unauthorized API key."
        ) from exc

    # 2. Rate Limits / Quotas (429)
    if any(k in err_str for k in ["429", "resource_exhausted", "quota", "rate limit"]):
        retry_delay = 2.0 ** attempt
        match = re.search(r"retry after ([0-9]+(?:\.[0-9]+)?)\s*s?", err_str)
        if match:
            try:
                parsed = float(match.group(1))
                retry_delay = min(max(parsed, 1.0), 30.0)
            except Exception:
                pass

        if attempt < max_retries:
            logger.warning(
                "Gemini rate limit encountered on attempt %d/%d. Backing off for %.1fs...",
                attempt,
                max_retries,
                retry_delay,
            )
            time.sleep(retry_delay)
            return  # Allow retry
        raise GeminiRateLimitError(
            "Google Gemini rate limit or quota exceeded. Please try again shortly."
        ) from exc

    # 3. Timeouts & Deadlines
    if any(k in err_str for k in ["deadline_exceeded", "timed out", "timeout"]):
        if attempt < max_retries:
            logger.warning("Gemini request timed out on attempt %d/%d. Retrying...", attempt, max_retries)
            time.sleep(1.0 * attempt)
            return  # Allow retry
        raise GeminiTimeoutError(
            "Google Gemini request exceeded the configured agent timeout."
        ) from exc

    # 4. Transient Server Errors (503 / 500 / Unavailable)
    if any(k in err_str for k in ["503", "unavailable", "server error", "internal error"]):
        if attempt < max_retries:
            logger.warning("Gemini transient server error on attempt %d/%d. Retrying...", attempt, max_retries)
            time.sleep(1.5 * attempt)
            return  # Allow retry
        raise GeminiProviderError(
            "Google Gemini upstream service is temporarily unavailable."
        ) from exc

    # 5. Schema Validation Errors
    if isinstance(exc, (ValidationError, GeminiResponseValidationError)):
        raise GeminiResponseValidationError(
            f"Gemini output failed schema validation: {exc}"
        ) from exc

    # 6. Unhandled Provider Errors
    raise GeminiProviderError(f"Google Gemini provider error: {exc}") from exc


# ==========================================
# Structured Output Invocation
# ==========================================

def invoke_structured_agent(
    schema: type[T],
    messages: list[BaseMessage],
    client: Any | None = None,
    max_retries: int = 3,
    timeout_seconds: float | None = None,
) -> T:
    """Execute a prompt against Gemini and guarantee schema-validated output.

    Parameters:
    - schema: Pydantic v2 model class to parse and validate against.
    - messages: Sequence of LangChain BaseMessage objects (SystemMessage, HumanMessage).
    - client: Optional pre-configured or mocked ChatGoogleGenerativeAI instance.
    - max_retries: Bounded attempts for transient failures (default: 3).
    - timeout_seconds: Optional timeout override.

    Returns:
    - Strictly validated instance of `schema`.

    Raises:
    - GeminiConfigurationError, GeminiAuthError, GeminiRateLimitError,
      GeminiTimeoutError, GeminiResponseValidationError, GeminiProviderError.
    """
    if client is None:
        client = get_gemini_client(timeout_seconds=timeout_seconds)

    # Wrap model with structured output guarantee
    try:
        structured_model = client.with_structured_output(schema)
    except Exception as exc:
        raise GeminiConfigurationError(f"Failed to bind structured schema {schema.__name__}: {exc}") from exc

    last_error: Exception | None = None

    for attempt in range(1, max_retries + 1):
        try:
            raw_result = structured_model.invoke(messages)

            if raw_result is None:
                raise GeminiResponseValidationError(
                    f"Gemini returned empty/null payload for {schema.__name__}."
                )

            # Ensure result matches expected Pydantic schema
            if isinstance(raw_result, schema):
                return raw_result

            if isinstance(raw_result, dict):
                return schema.model_validate(raw_result)

            raise GeminiResponseValidationError(
                f"Unexpected response type {type(raw_result)} for schema {schema.__name__}."
            )

        except (GeminiConfigurationError, GeminiAuthError, GeminiResponseValidationError):
            # Non-retryable configuration/auth/validation errors must bubble up immediately
            raise

        except Exception as exc:
            last_error = exc
            _classify_and_raise_error(exc, attempt=attempt, max_retries=max_retries)

    if last_error:
        raise GeminiProviderError(f"Exceeded max retries ({max_retries}) executing agent: {last_error}")
    raise GeminiProviderError("Agent execution terminated without valid output.")
