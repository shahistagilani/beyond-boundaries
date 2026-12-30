"""FastAPI application for Beyond Boundaries."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from beyond_api.agent.router import router as agent_router
from beyond_api.db import get_engine
from beyond_api.mcp_asgi import EnsureMcpSlash
from beyond_api.mcp_server import mcp
from beyond_api.oidc import reset_request_oidc_token, set_request_oidc_token
from beyond_api.routers import admin, lookups, opportunities
from beyond_api.schemas import HealthResponse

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
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@fastapi_app.middleware("http")
async def capture_vercel_oidc(request: Request, call_next):
    token = request.headers.get("x-vercel-oidc-token")
    handle = set_request_oidc_token(token)
    try:
        return await call_next(request)
    finally:
        reset_request_oidc_token(handle)


fastapi_app.include_router(lookups.router, prefix="/api/v1")
fastapi_app.include_router(opportunities.router, prefix="/api/v1")
fastapi_app.include_router(admin.router, prefix="/api/v1")
fastapi_app.include_router(agent_router, prefix="/api/v1")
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
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        database_ok = True
    except Exception:
        database_ok = False
    return HealthResponse(ok=True, database=database_ok)


# Vercel invokes this ASGI app. The wrapper accepts /api/mcp with or without a slash.
app = EnsureMcpSlash(fastapi_app)
