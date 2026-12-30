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


def sniff_image_type(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "image/gif"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def require_image_bytes(data: bytes, declared_type: str) -> str:
    sniffed = sniff_image_type(data)
    if sniffed is None or sniffed != declared_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload a JPEG, PNG, WebP, or GIF image.",
        )
    return sniffed


async def upload_bytes(pathname: str, data: bytes, content_type: str) -> str:
    settings = get_settings()
    token = settings.blob_read_write_token
    if not token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Image upload is not configured.",
        )
    content_type = require_image_bytes(data, content_type)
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
            detail="Image upload is not configured.",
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
    content_type = require_image_bytes(data, content_type)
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
