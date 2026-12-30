"""Admin-only chat endpoints for the LangGraph agent."""

from __future__ import annotations

import base64
import uuid
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from langgraph.types import Command
from pydantic import BaseModel, Field

from beyond_api.agent.checkpointer import open_checkpointer, remember_thread, thread_owner
from beyond_api.agent.graph import build_graph, public_result
from beyond_api.agent.tracing import configure_tracing
from beyond_api.auth import AdminIdentity, require_admin_identity
from beyond_api.blob import ALLOWED_TYPES, MAX_BYTES, upload_bytes

router = APIRouter(prefix="/admin/agent", tags=["admin-agent"])


class ChatRequest(BaseModel):
    thread_id: str | None = Field(default=None, description="Existing thread. Omit to start a new one.")
    message: str = Field(default="", description="Admin message, pasted text, or command.")
    url: str | None = Field(default=None, description="Opportunity page to fetch server-side.")
    image_url: str | None = Field(default=None, description="Poster image already stored in Vercel Blob.")
    action: str | None = Field(default=None, description="save_draft or edit. The agent does not publish.")
    edits: dict[str, Any] | None = Field(default=None, description="Field edits applied before the draft is saved.")


def _owner(identity: AdminIdentity) -> str:
    return identity.email or identity.actor


def _assert_thread(thread_id: str, owner: str) -> None:
    existing = thread_owner(thread_id)
    if existing is None:
        remember_thread(thread_id, owner)
        return
    if existing != owner:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Thread not found.")


def _interrupt_payload(result: Any) -> dict[str, Any] | None:
    interrupts = None
    if isinstance(result, dict):
        interrupts = result.get("__interrupt__")
    if not interrupts:
        return None
    first = interrupts[0]
    value = getattr(first, "value", first)
    return value if isinstance(value, dict) else {"prompt": str(value)}


@router.post("/chat", summary="Send one admin agent message")
def chat(payload: ChatRequest, identity: AdminIdentity = Depends(require_admin_identity)) -> dict[str, Any]:
    configure_tracing()
    owner = _owner(identity)
    thread_id = payload.thread_id or f"{owner}:{uuid.uuid4()}"
    _assert_thread(thread_id, owner)
    config = {"configurable": {"thread_id": thread_id}}
    with open_checkpointer() as saver:
        graph = build_graph(saver)
        snapshot = graph.get_state(config)
        waiting = bool(snapshot.next)
        if waiting:
            resume = {
                "action": payload.action or _action_from_message(payload.message),
                "edits": payload.edits or {},
                "message": payload.message,
            }
            result = graph.invoke(Command(resume=resume), config)
        else:
            result = graph.invoke(
                {
                    "actor": owner,
                    "message": payload.message,
                    "source_url": payload.url,
                    "image_url": payload.image_url,
                    "page_text": "",
                },
                config,
            )
        state = graph.get_state(config).values
    interrupt_payload = _interrupt_payload(result)
    body = public_result(state, interrupt_payload)
    body["thread_id"] = thread_id
    body["waiting_for_confirmation"] = interrupt_payload is not None
    return body


@router.post("/photo", summary="Upload a poster photo for the agent")
async def upload_photo(
    file: UploadFile = File(...),
    identity: AdminIdentity = Depends(require_admin_identity),
) -> dict[str, str]:
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Upload a JPEG, PNG, WebP, or GIF image.")
    data = await file.read()
    if not data or len(data) > MAX_BYTES:
        raise HTTPException(status_code=400, detail="Images must be 4 MB or smaller.")
    from beyond_api.blob import require_image_bytes

    content_type = require_image_bytes(data, content_type)
    pathname = f"agent-posters/{uuid.uuid4().hex}{ALLOWED_TYPES[content_type]}"
    url = await upload_bytes(pathname, data, content_type)
    return {"image_url": url, "owner": _owner(identity)}


@router.post("/chat-with-photo", summary="Send a message and poster in one request")
async def chat_with_photo(
    message: str = Form(""),
    url: str | None = Form(None),
    thread_id: str | None = Form(None),
    file: UploadFile | None = File(None),
    identity: AdminIdentity = Depends(require_admin_identity),
) -> dict[str, Any]:
    image_url = None
    image_data_url = None
    if file is not None:
        content_type = (file.content_type or "").lower()
        data = await file.read()
        if content_type not in ALLOWED_TYPES or not data or len(data) > MAX_BYTES:
            raise HTTPException(status_code=400, detail="Upload a JPEG, PNG, WebP, or GIF image up to 4 MB.")
        from beyond_api.blob import require_image_bytes

        content_type = require_image_bytes(data, content_type)
        image_data_url = f"data:{content_type};base64,{base64.b64encode(data).decode()}"
        try:
            pathname = f"agent-posters/{uuid.uuid4().hex}{ALLOWED_TYPES[content_type]}"
            image_url = await upload_bytes(pathname, data, content_type)
        except HTTPException:
            # Local or preview setups without Blob can still read the photo.
            image_url = None
    configure_tracing()
    owner = _owner(identity)
    thread = thread_id or f"{owner}:{uuid.uuid4()}"
    _assert_thread(thread, owner)
    config = {"configurable": {"thread_id": thread}}
    with open_checkpointer() as saver:
        graph = build_graph(saver)
        result = graph.invoke(
            {
                "actor": owner,
                "message": message,
                "source_url": url,
                "image_url": image_url,
                "image_data_url": image_data_url,
                "page_text": "",
            },
            config,
        )
        state = graph.get_state(config).values
    interrupt_payload = _interrupt_payload(result)
    body = public_result(state, interrupt_payload)
    body["thread_id"] = thread
    body["waiting_for_confirmation"] = interrupt_payload is not None
    return body


def _action_from_message(message: str) -> str:
    return "save_draft"
