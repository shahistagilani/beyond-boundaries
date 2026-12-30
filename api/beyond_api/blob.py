"""Upload opportunity images to Vercel Blob."""

from __future__ import annotations

import uuid

import httpx
from fastapi import HTTPException, UploadFile, status

from beyond_api.config import get_settings

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_BYTES = 4 * 1024 * 1024


async def upload_bytes(pathname: str, data: bytes, content_type: str) -> str:
    settings = get_settings()
    token = settings.blob_read_write_token
    if not token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="BLOB_READ_WRITE_TOKEN is not configured.",
        )
    try:
        response = httpx.put(
            f"https://blob.vercel-storage.com/{pathname}",
            headers={
                "Authorization": f"Bearer {token}",
                "x-content-type": content_type,
                "x-add-random-suffix": "0",
                "x-allow-overwrite": "1",
            },
            content=data,
            timeout=30.0,
        )
        response.raise_for_status()
        url = response.json().get("url")
        if not url:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Vercel Blob did not return a URL.",
            )
        return str(url)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not upload the image to Vercel Blob.",
        ) from exc


async def upload_opportunity_image(opportunity_id: uuid.UUID, file: UploadFile) -> str:
    settings = get_settings()
    token = settings.blob_read_write_token
    if not token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="BLOB_READ_WRITE_TOKEN is not configured.",
        )
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload a JPEG, PNG, WebP, or GIF image.",
        )
    data = await file.read()
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The image file is empty.")
    if len(data) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Images must be 4 MB or smaller.",
        )
    pathname = f"opportunities/{opportunity_id}/{uuid.uuid4().hex}{ALLOWED_TYPES[content_type]}"
    try:
        response = httpx.put(
            f"https://blob.vercel-storage.com/{pathname}",
            headers={
                "Authorization": f"Bearer {token}",
                "x-content-type": content_type,
                "x-add-random-suffix": "0",
                "x-allow-overwrite": "1",
            },
            content=data,
            timeout=30.0,
        )
        response.raise_for_status()
        url = response.json().get("url")
        if not url:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Vercel Blob did not return a URL.",
            )
        return str(url)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not upload the image to Vercel Blob.",
        ) from exc
