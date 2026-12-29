"""FastAPI application for Beyond Boundaries."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from beyond_api.db import get_engine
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

app = FastAPI(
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def mcp_trailing_slash(request: Request, call_next):
    # Starlette mounts redirect /api/mcp to /api/mcp/, which breaks MCP POST clients.
    if request.scope.get("path") == "/api/mcp":
        request.scope["path"] = "/api/mcp/"
    return await call_next(request)


@app.middleware("http")
async def capture_vercel_oidc(request: Request, call_next):
    token = request.headers.get("x-vercel-oidc-token")
    handle = set_request_oidc_token(token)
    try:
        return await call_next(request)
    finally:
        reset_request_oidc_token(handle)


app.include_router(lookups.router, prefix="/api/v1")
app.include_router(opportunities.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.mount("/api/mcp", mcp_app)


@app.get(
    "/api/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health check",
    description="Report whether the API process is up and whether Postgres answers a simple query.",
)
@app.get(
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
