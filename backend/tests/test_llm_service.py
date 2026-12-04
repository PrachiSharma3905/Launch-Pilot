"""Automated unit tests for the Gemini LLM service layer.

Tests:
1. Missing API key raises GeminiConfigurationError.
2. Auth failure raises GeminiAuthError.
3. Rate limits (429) trigger retries and raise GeminiRateLimitError when exhausted.
4. Timeouts trigger retries and raise GeminiTimeoutError when exhausted.
5. Transient 503 errors recover upon retry.
6. Persistent provider errors raise GeminiProviderError.
7. Malformed output raises GeminiResponseValidationError.
8. No data fabrication: failures always raise exceptions and never return fake success.
"""

from unittest.mock import MagicMock, patch
import pytest
from pydantic import BaseModel, Field

from app.services.llm import (
    get_gemini_client,
    invoke_structured_agent,
    GeminiConfigurationError,
    GeminiAuthError,
    GeminiRateLimitError,
    GeminiTimeoutError,
    GeminiResponseValidationError,
    GeminiProviderError,
)


class SampleSchema(BaseModel):
    title: str = Field(..., min_length=1)
    score: int = Field(..., ge=0)


# ==========================================
# 1. Configuration & Missing Key Tests
# ==========================================

def test_missing_api_key_raises_configuration_error(monkeypatch):
    """Client creation must fail explicitly when GEMINI_API_KEY is not set."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    from app.config import get_settings
    get_settings.cache_clear()

    with pytest.raises(GeminiConfigurationError) as exc_info:
        get_gemini_client()
    assert "GEMINI_API_KEY is not configured" in str(exc_info.value)


def test_placeholder_api_key_raises_configuration_error(monkeypatch):
    """Client creation must reject placeholder 'your_gemini_api_key_here'."""
    monkeypatch.setenv("GEMINI_API_KEY", "your_gemini_api_key_here")
    from app.config import get_settings
    get_settings.cache_clear()

    with pytest.raises(GeminiConfigurationError):
        get_gemini_client()


# ==========================================
# 2. Authentication Error Tests
# ==========================================

def test_auth_failure_raises_gemini_auth_error():
    """Unauthenticated or invalid API key errors must map to GeminiAuthError."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = Exception("API_KEY_INVALID: User not authenticated")
    mock_client.with_structured_output.return_value = mock_structured

    with pytest.raises(GeminiAuthError) as exc_info:
        invoke_structured_agent(
            schema=SampleSchema,
            messages=[],
            client=mock_client,
            max_retries=1,
        )
    assert "authentication failed" in str(exc_info.value).lower()


# ==========================================
# 3. Rate Limit & Retries Tests
# ==========================================

def test_rate_limit_exhausted_raises_rate_limit_error():
    """Exhausted rate limit (429) retries up to max_retries, then raises GeminiRateLimitError."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = Exception("429 Resource has been exhausted (e.g. check quota)")
    mock_client.with_structured_output.return_value = mock_structured

    with patch("time.sleep"):  # Avoid test delays
        with pytest.raises(GeminiRateLimitError):
            invoke_structured_agent(
                schema=SampleSchema,
                messages=[],
                client=mock_client,
                max_retries=2,
            )
    assert mock_structured.invoke.call_count == 2


# ==========================================
# 4. Timeout Error Tests
# ==========================================

def test_timeout_exhausted_raises_timeout_error():
    """Timeouts must be classified and raise GeminiTimeoutError."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = Exception("Deadline_exceeded: Request timed out")
    mock_client.with_structured_output.return_value = mock_structured

    with patch("time.sleep"):
        with pytest.raises(GeminiTimeoutError):
            invoke_structured_agent(
                schema=SampleSchema,
                messages=[],
                client=mock_client,
                max_retries=2,
            )
    assert mock_structured.invoke.call_count == 2


# ==========================================
# 5. Transient Server Error Recovery Tests
# ==========================================

def test_transient_503_recovers_on_retry():
    """A transient 503 error on attempt 1 must retry and succeed on attempt 2."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    valid_obj = SampleSchema(title="Recovered Venture", score=95)
    mock_structured.invoke.side_effect = [
        Exception("503 Service Unavailable"),
        valid_obj,
    ]
    mock_client.with_structured_output.return_value = mock_structured

    with patch("time.sleep"):
        result = invoke_structured_agent(
            schema=SampleSchema,
            messages=[],
            client=mock_client,
            max_retries=3,
        )
    assert result.title == "Recovered Venture"
    assert result.score == 95
    assert mock_structured.invoke.call_count == 2


# ==========================================
# 6. Malformed Response & Validation Tests
# ==========================================

def test_none_response_raises_validation_error():
    """Null or empty response must raise GeminiResponseValidationError."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.return_value = None
    mock_client.with_structured_output.return_value = mock_structured

    with pytest.raises(GeminiResponseValidationError):
        invoke_structured_agent(
            schema=SampleSchema,
            messages=[],
            client=mock_client,
            max_retries=1,
        )


def test_malformed_dict_raises_validation_error():
    """Dictionary missing required fields must raise GeminiResponseValidationError."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.return_value = {"title": "Missing Score Field"}
    mock_client.with_structured_output.return_value = mock_structured

    with pytest.raises(GeminiResponseValidationError):
        invoke_structured_agent(
            schema=SampleSchema,
            messages=[],
            client=mock_client,
            max_retries=1,
        )


# ==========================================
# 7. Non-Fabrication Verification
# ==========================================

def test_service_never_returns_fabricated_success_on_failure():
    """Verify that an arbitrary provider error never silently falls back to dummy data."""
    mock_client = MagicMock()
    mock_structured = MagicMock()
    mock_structured.invoke.side_effect = RuntimeError("Fatal LLM infrastructure crash")
    mock_client.with_structured_output.return_value = mock_structured

    with pytest.raises(GeminiProviderError) as exc_info:
        invoke_structured_agent(
            schema=SampleSchema,
            messages=[],
            client=mock_client,
            max_retries=1,
        )
    assert "Fatal LLM infrastructure crash" in str(exc_info.value)
