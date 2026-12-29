"""FastAPI application for Beyond Boundaries."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from beyond_api.db import get_engine
from beyond_api.oidc import reset_request_oidc_token, set_request_oidc_token
from beyond_api.routers import admin, lookups, opportunities
from beyond_api.schemas import HealthResponse

app = FastAPI(
    title="Beyond Boundaries API",
    version="1.0.0",
    summary="Catalogue API for learning opportunities open to students in India.",
    description=(
        "Public read endpoints list, filter, and search scholarships, exchanges, fellowships, "
        "conferences, Model UN, internships, and externships. Admin endpoints require "
        "Authorization: Bearer <ADMIN_API_TOKEN>. These OpenAPI descriptions are written so a later "
        "agent can treat each operation as a tool."
    ),
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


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
