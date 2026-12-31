"""FastAPI application for Beyond Boundaries."""

from __future__ import annotations

import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from sqlalchemy import text

from beyond_api.db import get_engine, get_session_factory
from beyond_api.mcp_asgi import EnsureMcpSlash
from beyond_api.mcp_server import mcp
from beyond_api.oidc import reset_request_oidc_token, set_request_oidc_token
from beyond_api.queries import list_opportunities, public_filters
from beyond_api.rate_limit import RateLimitExceeded, enforce_rate_limit
from beyond_api.routers import admin, lookups, opportunities
from beyond_api.schemas import HealthResponse
from beyond_api.timing import server_timing_header, start_request_timing, timed

mcp_app = mcp.http_app(
    path="/",
    stateless_http=True,
    json_response=True,
    allowed_hosts=["*"],
    allowed_origins=["*"],
)

fastapi_app = FastAPI(
    title="Beyond Boundaries API",
    version="1.0.0",
    summary="Catalogue API for learning opportunities open to students in India.",
    description=(
        "Public read endpoints list, filter, and search scholarships, exchanges, fellowships, "
        "conferences, Model UN, internships, and externships. Admin endpoints accept a Neon Auth "
        "JWT or the service ADMIN_API_TOKEN. MCP tools are mounted at /api/mcp."
    ),
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=mcp_app.lifespan,
)

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https://([a-z0-9-]+\.)*vercel\.app|http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["Server-Timing", "Retry-After", "X-RateLimit-Limit", "X-RateLimit-Remaining"],
)


@fastapi_app.middleware("http")
async def capture_vercel_oidc(request: Request, call_next):
    token = request.headers.get("x-vercel-oidc-token")
    handle = set_request_oidc_token(token)
    try:
        return await call_next(request)
    finally:
        reset_request_oidc_token(handle)


@fastapi_app.middleware("http")
async def add_timing_and_cache(request: Request, call_next):
    start_request_timing()
    started = time.perf_counter()
    path = request.url.path
    limit_status = None
    try:
        limit_status = enforce_rate_limit(request)
    except RateLimitExceeded as exc:
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Wait a minute and try again."},
            headers={
                "Retry-After": str(exc.retry_after),
                "X-RateLimit-Limit": str(exc.limit),
                "X-RateLimit-Remaining": "0",
            },
        )
    if path.startswith("/api/v1/admin/agent") and not getattr(fastapi_app.state, "agent_loaded", False):
        from beyond_api.agent.router import router as agent_router

        fastapi_app.include_router(agent_router, prefix="/api/v1")
        fastapi_app.state.agent_loaded = True
    response = await call_next(request)
    total_ms = (time.perf_counter() - started) * 1000
    timing = server_timing_header()
    response.headers["Server-Timing"] = f"app;dur={total_ms:.1f}" + (f", {timing}" if timing else "")
    if path.startswith("/api/v1/admin") or path.startswith("/api/mcp"):
        response.headers["Cache-Control"] = "no-store"
    elif request.method == "GET" and path == "/api/v1/lookups":
        cache = "public, s-maxage=3600, stale-while-revalidate=86400"
        response.headers["Cache-Control"] = cache
        response.headers["CDN-Cache-Control"] = cache
        response.headers["Vercel-CDN-Cache-Control"] = cache
    elif request.method == "GET" and path.startswith("/api/v1/opportunities"):
        cache = "public, s-maxage=60, stale-while-revalidate=86400"
        response.headers["Cache-Control"] = cache
        response.headers["CDN-Cache-Control"] = cache
        response.headers["Vercel-CDN-Cache-Control"] = cache
    if limit_status is not None:
        response.headers["X-RateLimit-Limit"] = str(limit_status.limit)
        response.headers["X-RateLimit-Remaining"] = str(limit_status.remaining)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if not path.startswith("/api/docs") and not path.startswith("/api/redoc"):
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
        )
    return response


fastapi_app.include_router(lookups.router, prefix="/api/v1")
fastapi_app.include_router(opportunities.router, prefix="/api/v1")
fastapi_app.include_router(admin.router, prefix="/api/v1")
fastapi_app.mount("/api/mcp", mcp_app)


@fastapi_app.get(
    "/api/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health check",
    description="Report whether the API process is up and whether Postgres answers a simple query.",
)
@fastapi_app.get(
    "/api/v1/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health check",
    description="Report whether the API process is up and whether Postgres answers a simple query.",
)
def health() -> HealthResponse:
    database_ok = False
    try:
        with timed("db"):
            with get_engine().connect() as connection:
                connection.execute(text("SELECT 1"))
        database_ok = True
    except Exception:
        database_ok = False
    return HealthResponse(ok=True, database=database_ok)


SITE_ORIGIN = "https://beyond-boundaries-chi.vercel.app"


@fastapi_app.get("/robots.txt", include_in_schema=False)
@fastapi_app.get("/api/robots.txt", include_in_schema=False)
def robots_txt() -> PlainTextResponse:
    body = "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin",
            f"Sitemap: {SITE_ORIGIN}/sitemap.xml",
            "",
        ]
    )
    return PlainTextResponse(body, media_type="text/plain")


@fastapi_app.get("/sitemap.xml", include_in_schema=False)
@fastapi_app.get("/api/sitemap.xml", include_in_schema=False)
def sitemap_xml() -> Response:
    session = get_session_factory()()
    try:
        urls = ["/", "/explore", "/about", "/submit", "/guide", "/privacy"]
        page = 1
        while True:
            rows, total = list_opportunities(
                session,
                public_filters(),
                page=page,
                page_size=100,
                sort="title",
            )
            urls.extend(f"/opportunities/{row.slug}" for row in rows)
            if page * 100 >= total or not rows:
                break
            page += 1
    finally:
        session.close()
    items = "\n".join(
        f"  <url><loc>{SITE_ORIGIN}{path}</loc></url>" for path in urls
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{items}\n"
        "</urlset>\n"
    )
    return Response(content=xml, media_type="application/xml")


app = EnsureMcpSlash(fastapi_app)
