"""Runtime configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", ".env.local"), extra="ignore")

    database_url: str | None = Field(default=None, alias="DATABASE_URL")
    database_url_unpooled: str | None = Field(default=None, alias="DATABASE_URL_UNPOOLED")
    admin_api_token: str | None = Field(default=None, alias="ADMIN_API_TOKEN")
    blob_read_write_token: str | None = Field(default=None, alias="BLOB_READ_WRITE_TOKEN")
    ai_gateway_api_key: str | None = Field(default=None, alias="AI_GATEWAY_API_KEY")
    vercel_oidc_token: str | None = Field(default=None, alias="VERCEL_OIDC_TOKEN")
    embedding_model: str = Field(
        default="openai/text-embedding-3-small",
        alias="EMBEDDING_MODEL",
    )
    embedding_dimensions: int = Field(default=1536, alias="EMBEDDING_DIMENSIONS")
    ai_gateway_base_url: str = Field(
        default="https://ai-gateway.vercel.sh/v1",
        alias="AI_GATEWAY_BASE_URL",
    )
    vercel_env: str | None = Field(default=None, alias="VERCEL_ENV")
    neon_auth_base_url: str | None = Field(default=None, alias="NEON_AUTH_BASE_URL")
    neon_auth_jwks_url: str | None = Field(default=None, alias="NEON_AUTH_JWKS_URL")
    admin_emails: str | None = Field(default=None, alias="ADMIN_EMAILS")
    agent_model: str = Field(default="google/gemini-2.5-flash", alias="AGENT_MODEL")
    langsmith_api_key: str | None = Field(default=None, alias="LANGSMITH_API_KEY")

    def sqlalchemy_url(self, *, pooled: bool = True) -> str:
        raw = self.database_url if pooled else (self.database_url_unpooled or self.database_url)
        if not raw:
            raw = "postgresql+psycopg://bb:bb@127.0.0.1:5432/beyond_boundaries"
        return normalize_database_url(raw)

    def gateway_token(self) -> str | None:
        return self.ai_gateway_api_key or self.vercel_oidc_token


def normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
