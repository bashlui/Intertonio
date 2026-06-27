"""HTTP client helpers that translate raw httpx errors into ProviderError subtypes.

Every upstream call should go through ``provider_request`` so that network
failures, auth rejections, and unexpected status codes are surfaced as typed
exceptions rather than silently swallowed or leaked as raw tracebacks.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from errors import (
    ProviderAuthError,
    ProviderDataError,
    ProviderHTTPError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)

logger = logging.getLogger("proxy.providers")

DEFAULT_TIMEOUT = 10.0


async def provider_request(
    client: httpx.AsyncClient,
    *,
    provider: str,
    method: str,
    url: str,
    timeout: float = DEFAULT_TIMEOUT,
    **kwargs: Any,
) -> httpx.Response:
    """Send an HTTP request and translate transport/HTTP errors into ProviderErrors.

    Returns the ``httpx.Response`` on success (2xx). Raises a descriptive
    ``ProviderError`` subclass for every failure mode so callers never need
    bare ``try/except`` around HTTP calls.
    """
    try:
        response = await client.request(method, url, timeout=timeout, **kwargs)
    except httpx.TimeoutException:
        raise ProviderTimeoutError(provider, timeout)
    except httpx.ConnectError as exc:
        raise ProviderUnavailableError(provider, str(exc)) from exc
    except httpx.HTTPError as exc:
        raise ProviderUnavailableError(provider, str(exc)) from exc

    if response.status_code in (401, 403):
        raise ProviderAuthError(provider, response.status_code)

    if response.status_code >= 400:
        body = response.text[:500]
        raise ProviderHTTPError(provider, response.status_code, body)

    return response


def parse_json_or_raise(response: httpx.Response, provider: str) -> Any:
    """Parse JSON from a response, raising ProviderDataError on failure."""
    try:
        return response.json()
    except Exception as exc:
        raise ProviderDataError(
            provider,
            f"Invalid JSON in response: {exc}",
        ) from exc
