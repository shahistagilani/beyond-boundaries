"""Opportunity embeddings via Vercel AI Gateway, with graceful fallback."""

from __future__ import annotations

import logging
import os
from typing import Any

import httpx

from beyond_api.config import get_settings
from beyond_api.models import Opportunity
from beyond_api.oidc import get_request_oidc_token

logger = logging.getLogger(__name__)


def embedding_text(opportunity: Opportunity) -> str:
    parts = [
        opportunity.title,
        opportunity.summary,
        opportunity.description,
        opportunity.offered_by,
        opportunity.offered_by_details,
        opportunity.education_levels,
        opportunity.fields_of_study,
        opportunity.eligibility_notes,
        opportunity.funding_amount,
        opportunity.funding_notes,
        opportunity.city,
        opportunity.country,
        opportunity.tags,
        opportunity.timeline_notes,
    ]
    if opportunity.category is not None:
        parts.append(opportunity.category.label)
    if opportunity.location_mode is not None:
        parts.append(opportunity.location_mode.label)
    if opportunity.funding_type is not None:
        parts.append(opportunity.funding_type.label)
    return "\n".join(part.strip() for part in parts if part and str(part).strip())


def gateway_token() -> str | None:
    """Prefer an explicit API key, then the current request OIDC header, then env."""
    settings = get_settings()
    return (
        settings.ai_gateway_api_key
        or get_request_oidc_token()
        or os.getenv("VERCEL_OIDC_TOKEN")
        or settings.vercel_oidc_token
    )


def embeddings_configured() -> bool:
    return bool(gateway_token())


def embed_texts(texts: list[str]) -> list[list[float]] | None:
    settings = get_settings()
    token = gateway_token()
    if not token or not texts:
        return None
    try:
        response = httpx.post(
            f"{settings.ai_gateway_base_url.rstrip('/')}/embeddings",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={"model": settings.embedding_model, "input": texts},
            timeout=30.0,
        )
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        data = sorted(payload.get("data") or [], key=lambda item: item.get("index", 0))
        vectors = [item.get("embedding") for item in data]
        if len(vectors) != len(texts) or any(not isinstance(vector, list) for vector in vectors):
            logger.warning("AI Gateway embedding response was incomplete")
            return None
        return vectors  # type: ignore[return-value]
    except Exception:
        logger.exception("Embedding request failed; saving will continue without a vector")
        return None


def embed_query(query: str) -> list[float] | None:
    vectors = embed_texts([query])
    if not vectors:
        return None
    return vectors[0]


def maybe_set_embedding(opportunity: Opportunity) -> bool:
    """Fill embedding when the gateway is available. Never raises to the caller."""
    try:
        text = embedding_text(opportunity)
        if not text:
            return False
        vectors = embed_texts([text])
        if not vectors:
            return False
        opportunity.embedding = vectors[0]
        return True
    except Exception:
        logger.exception("Failed to compute embedding for %s", opportunity.slug)
        return False


def backfill_missing_embeddings(session, *, limit: int = 50) -> dict[str, int]:
    """Embed a bounded batch of rows that still have a null embedding."""
    from sqlalchemy import select

    from beyond_api.queries import opportunity_load_options

    rows = list(
        session.scalars(
            select(Opportunity)
            .options(*opportunity_load_options())
            .where(Opportunity.deleted_at.is_(None), Opportunity.embedding.is_(None))
            .order_by(Opportunity.updated_at.desc())
            .limit(limit)
        ).unique()
    )
    updated = 0
    if not embeddings_configured():
        return {"attempted": len(rows), "updated": 0, "skipped": len(rows)}

    texts = [embedding_text(row) for row in rows]
    vectors = embed_texts(texts) if texts else []
    if vectors:
        for row, vector in zip(rows, vectors, strict=False):
            row.embedding = vector
            updated += 1
    else:
        for row in rows:
            if maybe_set_embedding(row):
                updated += 1
    session.commit()
    return {"attempted": len(rows), "updated": updated, "skipped": len(rows) - updated}
