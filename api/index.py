"""Vercel FastAPI entrypoint. The ASGI application is exported as `app`."""

import logging
import time

_started = time.perf_counter()
from beyond_api.main import app

logging.getLogger("beyond_api").info("api import %.3fs", time.perf_counter() - _started)

__all__ = ["app"]
