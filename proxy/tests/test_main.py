"""Tests for the proxy BFF (FastAPI app in proxy/main.py)."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.fixture()
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://testserver")


# ---------------------------------------------------------------------------
# Health endpoint
# ---------------------------------------------------------------------------
class TestHealthEndpoint:
    @pytest.mark.anyio
    async def test_health_returns_200(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200

    @pytest.mark.anyio
    async def test_health_returns_ok_status(self, client: AsyncClient):
        response = await client.get("/health")
        data = response.json()
        assert data == {"status": "ok"}

    @pytest.mark.anyio
    async def test_health_content_type_json(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.headers["content-type"] == "application/json"


# ---------------------------------------------------------------------------
# CORS middleware
# ---------------------------------------------------------------------------
class TestCORSMiddleware:
    @pytest.mark.anyio
    async def test_cors_allows_any_origin(self, client: AsyncClient):
        response = await client.options(
            "/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert response.headers.get("access-control-allow-origin") == "*"

    @pytest.mark.anyio
    async def test_cors_allows_different_origin(self, client: AsyncClient):
        response = await client.options(
            "/health",
            headers={
                "Origin": "http://example.com",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert response.headers.get("access-control-allow-origin") == "*"

    @pytest.mark.anyio
    async def test_cors_allows_all_methods(self, client: AsyncClient):
        response = await client.options(
            "/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )
        allowed = response.headers.get("access-control-allow-methods", "")
        assert "POST" in allowed or "*" in allowed

    @pytest.mark.anyio
    async def test_cors_allows_all_headers(self, client: AsyncClient):
        response = await client.options(
            "/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "X-Custom-Header",
            },
        )
        allowed = response.headers.get("access-control-allow-headers", "")
        assert "x-custom-header" in allowed.lower() or "*" in allowed

    @pytest.mark.anyio
    async def test_get_includes_cors_header(self, client: AsyncClient):
        response = await client.get(
            "/health",
            headers={"Origin": "http://localhost:3000"},
        )
        assert response.headers.get("access-control-allow-origin") == "*"


# ---------------------------------------------------------------------------
# App metadata
# ---------------------------------------------------------------------------
class TestAppMetadata:
    def test_app_title(self):
        assert app.title == "Employee Aggregator Proxy"

    def test_health_route_registered(self):
        routes = [r.path for r in app.routes if hasattr(r, "path")]
        assert "/health" in routes


# ---------------------------------------------------------------------------
# 404 for unknown routes
# ---------------------------------------------------------------------------
class TestUnknownRoutes:
    @pytest.mark.anyio
    async def test_unknown_path_returns_404(self, client: AsyncClient):
        response = await client.get("/nonexistent")
        assert response.status_code == 404

    @pytest.mark.anyio
    async def test_unknown_path_json_detail(self, client: AsyncClient):
        response = await client.get("/nonexistent")
        data = response.json()
        assert "detail" in data
