"""Proxy (BFF) — STARTER SKELETON.

This is intentionally almost empty. Your task is to turn this into a proxy that:
  1. fetches employees from the three Provider APIs,
  2. normalizes each Provider's shape into one canonical Employee model you design,
  3. resolves duplicate people that appear across Providers and merges them,
  4. exposes the result to the frontend.

See the top-level README.md for the Provider URLs and credentials. Structure the
code however you think is best — there are no required files or function names.

Run:  uv run uvicorn main:app --port 8000 --reload
Docs: http://localhost:8000/docs
"""

from __future__ import annotations

import logging
import os
import traceback

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from errors import (
    ProviderAuthError,
    ProviderError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger("proxy")

app = FastAPI(title="Employee Aggregator Proxy")

# Open CORS for local frontend dev — not part of the exercise, leave as-is.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ProviderAuthError)
async def handle_provider_auth_error(
    request: Request, exc: ProviderAuthError
) -> JSONResponse:
    logger.error("Auth failure for provider %s: %s", exc.provider, exc)
    return JSONResponse(
        status_code=502,
        content={
            "error": "provider_auth_error",
            "provider": exc.provider,
            "detail": str(exc),
        },
    )


@app.exception_handler(ProviderTimeoutError)
async def handle_provider_timeout(
    request: Request, exc: ProviderTimeoutError
) -> JSONResponse:
    logger.error("Timeout for provider %s: %s", exc.provider, exc)
    return JSONResponse(
        status_code=504,
        content={
            "error": "provider_timeout",
            "provider": exc.provider,
            "detail": str(exc),
        },
    )


@app.exception_handler(ProviderUnavailableError)
async def handle_provider_unavailable(
    request: Request, exc: ProviderUnavailableError
) -> JSONResponse:
    logger.error("Provider %s unavailable: %s", exc.provider, exc)
    return JSONResponse(
        status_code=502,
        content={
            "error": "provider_unavailable",
            "provider": exc.provider,
            "detail": str(exc),
        },
    )


@app.exception_handler(ProviderError)
async def handle_provider_error(
    request: Request, exc: ProviderError
) -> JSONResponse:
    logger.error("Provider %s error: %s", exc.provider, exc)
    return JSONResponse(
        status_code=502,
        content={
            "error": "provider_error",
            "provider": exc.provider,
            "detail": str(exc),
        },
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.error(
        "Unhandled exception on %s %s:\n%s",
        request.method,
        request.url.path,
        traceback.format_exc(),
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": "An unexpected error occurred. Check server logs.",
        },
    )


PROVIDER_URLS = {
    "atlas": os.environ.get("ATLAS_BASE_URL", "http://localhost:9001"),
    "beacon": os.environ.get("BEACON_BASE_URL", "http://localhost:9002"),
    "cobalt": os.environ.get("COBALT_BASE_URL", "http://localhost:9003"),
}


@app.get("/health")
async def health() -> dict:
    """Health check that also probes upstream providers."""
    provider_statuses: dict[str, str] = {}
    overall = "ok"

    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, base_url in PROVIDER_URLS.items():
            try:
                resp = await client.get(f"{base_url}/health")
                resp.raise_for_status()
                provider_statuses[name] = "ok"
            except httpx.TimeoutException:
                logger.warning("Health check timeout for provider %s", name)
                provider_statuses[name] = "timeout"
                overall = "degraded"
            except httpx.ConnectError:
                logger.warning("Provider %s unreachable at %s", name, base_url)
                provider_statuses[name] = "unreachable"
                overall = "degraded"
            except httpx.HTTPStatusError as exc:
                logger.warning(
                    "Provider %s health returned %d", name, exc.response.status_code
                )
                provider_statuses[name] = f"error ({exc.response.status_code})"
                overall = "degraded"
            except httpx.HTTPError as exc:
                logger.warning("Provider %s health check failed: %s", name, exc)
                provider_statuses[name] = "error"
                overall = "degraded"

    return {"status": overall, "providers": provider_statuses}


# TODO(candidate): build the aggregation endpoint(s) here.
