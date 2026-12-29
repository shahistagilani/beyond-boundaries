"""Vercel FastAPI entrypoint. The ASGI application is exported as `app`."""

from beyond_api.main import app

__all__ = ["app"]
