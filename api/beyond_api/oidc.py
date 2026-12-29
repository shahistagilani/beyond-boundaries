"""Request-scoped Vercel OIDC token for AI Gateway calls."""

from contextvars import ContextVar

_oidc_token: ContextVar[str | None] = ContextVar("vercel_oidc_token", default=None)


def set_request_oidc_token(token: str | None):
    return _oidc_token.set(token)


def reset_request_oidc_token(token) -> None:
    _oidc_token.reset(token)


def get_request_oidc_token() -> str | None:
    return _oidc_token.get()
