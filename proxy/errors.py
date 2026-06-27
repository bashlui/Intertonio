"""Structured exception hierarchy for upstream provider errors.

These exceptions ensure that failures from upstream HR providers are never
silently swallowed. Each exception carries the provider name so that error
handlers in main.py can log and return informative responses.
"""

from __future__ import annotations


class ProviderError(Exception):
    """Base class for all upstream provider errors."""

    def __init__(self, provider: str, message: str) -> None:
        self.provider = provider
        super().__init__(f"[{provider}] {message}")


class ProviderAuthError(ProviderError):
    """The provider rejected our credentials (HTTP 401/403)."""

    def __init__(self, provider: str, status_code: int) -> None:
        super().__init__(
            provider,
            f"Authentication failed (HTTP {status_code}). "
            "Check the API key / token configuration.",
        )


class ProviderTimeoutError(ProviderError):
    """The provider did not respond in time."""

    def __init__(self, provider: str, timeout_seconds: float) -> None:
        super().__init__(
            provider,
            f"Request timed out after {timeout_seconds}s.",
        )


class ProviderUnavailableError(ProviderError):
    """The provider could not be reached at all (connection refused, DNS, etc.)."""

    def __init__(self, provider: str, reason: str) -> None:
        super().__init__(provider, f"Unreachable: {reason}")


class ProviderHTTPError(ProviderError):
    """The provider returned a non-success HTTP status we didn't expect."""

    def __init__(self, provider: str, status_code: int, body: str) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(
            provider,
            f"HTTP {status_code}: {body[:200]}",
        )


class ProviderDataError(ProviderError):
    """The provider returned a response whose shape could not be parsed."""

    def __init__(self, provider: str, detail: str) -> None:
        super().__init__(provider, f"Unexpected response format: {detail}")
