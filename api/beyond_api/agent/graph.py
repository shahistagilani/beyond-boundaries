"""LangGraph admin agent: intake, extract, duplicate check, confirm, save."""

from __future__ import annotations

import re
from typing import Any, Literal, TypedDict
from uuid import UUID

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from beyond_api.agent.fetch import PageFetchError, fetch_page_text
from beyond_api.agent.normalise import normalise_extracted
from beyond_api.agent.model import ModelUnavailable, complete, complete_json
from beyond_api.catalogue import (
    create_opportunity_row,
    duplicate_detail,
    find_blocking_duplicate,
    set_status,
    update_opportunity_row,
)
from beyond_api.db import get_session_factory
from beyond_api.queries import OpportunityFilters, list_opportunities
from beyond_api.schemas import OpportunityPatch, OpportunityWrite
from beyond_api.serialize import serialize_opportunity

LOOKUP_DEFAULTS = {
    "category_code": "scholarship",
    "status_code": "draft",
}


class AgentState(TypedDict, total=False):
    actor: str
    message: str
    source_url: str | None
    image_url: str | None
    image_data_url: str | None
    page_text: str
    dropped_fields: list[str]
    source_conflicts: list[str]
    intent: str
    extracted: dict[str, Any]
    duplicates: list[dict[str, Any]]
    draft: dict[str, Any] | None
    decision: dict[str, Any]
    reply: str
    confirmation: dict[str, Any] | None
    error: str | None


def _session():
    return get_session_factory()()


def _slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug[:80] or "draft-opportunity"


def intake(state: AgentState) -> AgentState:
    page_text = state.get("page_text") or ""
    url = state.get("source_url")
    if url and not page_text:
        try:
            page_text = fetch_page_text(url)
        except PageFetchError:
            pasted = (state.get("message") or "").strip()
            has_other_source = bool(state.get("image_url") or state.get("image_data_url") or len(pasted) > 80)
            if not has_other_source:
                return {
                    "page_text": "",
                    "intent": "error",
                    "error": "page_unreadable",
                    "reply": (
                        "I couldn't read that page. Paste the opportunity text or upload a poster photo, "
                        "and I will draft it from that."
                    ),
                }
    return {"page_text": page_text, "error": None}


def classify(state: AgentState) -> AgentState:
    message = (state.get("message") or "").strip()
    lowered = message.lower()
    if state.get("source_url") or state.get("image_url") or state.get("image_data_url") or len(message) > 280:
        return {"intent": "create"}
    if lowered.startswith("add ") or ("draft" in lowered and "save" not in lowered):
        return {"intent": "create"}
    if lowered.startswith("search ") or lowered.startswith("find "):
        return {"intent": "search"}
    if "publish" in lowered:
        return {"intent": "publish_blocked"}
    if "archive" in lowered:
        return {"intent": "archive"}
    if lowered.startswith("update ") or lowered.startswith("set "):
        return {"intent": "update"}
    if state.get("draft") and lowered in {"save", "save draft", "confirm", "yes"}:
        return {"intent": "confirm"}
    return {"intent": "help"}


def route_intent(state: AgentState) -> Literal["extract", "command", "help"]:
    intent = state.get("intent") or "help"
    if intent == "error":
        return "help"
    if intent == "create":
        return "extract"
    if intent in {"search", "publish_blocked", "archive", "update", "confirm"}:
        return "command"
    return "help"


EXTRACT_KEYS = (
    "slug, title, category_code, official_url, summary, description, offered_by, offered_by_details, women_only, "
    "is_rolling, min_age, max_age, min_class, max_class, education_levels, fields_of_study, "
    "eligibility_basis_code, eligibility_notes, location_mode_code, city, country, "
    "funding_type_code, funding_amount, funding_notes, application_opens, application_deadline, "
    "program_start, program_end, timeline_notes, application_url, tags"
)
EXTRACT_RULES = (
    "Ignore site banners, cookie notices, cyberattack or outage notices, and unrelated news. "
    "If the page lists many programmes, extract the one the admin asked for, or the main programme "
    "the page is about. "
    "Use lookup codes only: category scholarship|grant|exchange|fellowship|conference|mun|internship|externship; "
    "location_mode online|in_person|hybrid; funding_type fully_funded|partial|stipend|free|paid; "
    "eligibility_basis merit|need|merit_and_need|open. status_code must be draft. "
    "women_only and is_rolling must be true or false, never null. "
    "tags must be a single comma-separated string, not a list. "
    "Use null when a fact is not stated. Dates must be YYYY-MM-DD."
)


def _blank(value: Any) -> bool:
    return value is None or value == "" or value == []


def merge_prefer_page(page_fields: dict[str, Any], note_fields: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Keep page values. Use notes only when the page left a field empty."""
    merged = dict(page_fields)
    conflicts: list[str] = []
    for key, note_value in note_fields.items():
        if key in {"status_code", "is_verified"}:
            continue
        page_value = merged.get(key)
        if _blank(page_value) and not _blank(note_value):
            merged[key] = note_value
            continue
        if not _blank(page_value) and not _blank(note_value) and str(page_value).strip().lower() != str(note_value).strip().lower():
            conflicts.append(key)
    return merged, conflicts


def _extract_json(state: AgentState, source_label: str, source_text: str, include_image: bool) -> dict[str, Any]:
    user_content: Any = (
        f"Extract the student opportunity itself as JSON with keys: {EXTRACT_KEYS}. "
        f"{EXTRACT_RULES}\n\n{source_label}:\n{source_text[:14000]}"
    )
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You extract one learning opportunity for students in India. "
                "The official page is the source of truth when it is present. "
                "Admin notes may fill gaps only. If a note conflicts with the page, keep the page value. "
                "Ignore homepage banners and incident notices. Reply with JSON only."
            ),
        },
    ]
    image = (state.get("image_data_url") or state.get("image_url")) if include_image else None
    if image:
        messages.append(
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_content if isinstance(user_content, str) else str(user_content)},
                    {"type": "image_url", "image_url": {"url": image}},
                ],
            }
        )
    else:
        messages.append({"role": "user", "content": user_content})
    return complete_json(messages)


def extract(state: AgentState) -> AgentState:
    page_text = (state.get("page_text") or "").strip()
    notes = (state.get("message") or "").strip()
    source_url = state.get("source_url")
    conflicts: list[str] = []
    try:
        if page_text:
            page_source = "\n\n".join(
                part for part in [f"Source URL: {source_url}" if source_url else "", page_text] if part
            )
            extracted = _extract_json(state, "PRIMARY PAGE", page_source, include_image=True)
            if notes:
                note_fields = _extract_json(state, "SECONDARY NOTES", notes, include_image=False)
                extracted, conflicts = merge_prefer_page(extracted, note_fields)
        else:
            fallback = "\n\n".join(part for part in [notes, f"Source URL: {source_url}" if source_url else ""] if part)
            extracted = _extract_json(state, "SOURCE", fallback or "No page text was available.", include_image=True)
    except ModelUnavailable:
        return {
            "error": "The extraction model is unavailable.",
            "reply": "The extraction model is unavailable. Try again in a moment.",
            "intent": "error",
        }
    except Exception:
        return {
            "error": "Could not extract opportunity fields.",
            "reply": "Could not extract opportunity fields from that source.",
            "intent": "error",
        }
    title = str(extracted.get("title") or "Untitled opportunity").strip()
    extracted["title"] = title
    extracted["slug"] = str(extracted.get("slug") or _slugify(title))
    extracted["status_code"] = "draft"
    extracted["is_verified"] = False
    extracted["category_code"] = extracted.get("category_code") or LOOKUP_DEFAULTS["category_code"]
    extracted["official_url"] = extracted.get("official_url") or state.get("source_url") or "https://example.com"
    if state.get("image_url") and not extracted.get("image_url"):
        extracted["image_url"] = state.get("image_url")
        extracted["image_alt"] = extracted.get("image_alt") or title
    return {"extracted": extracted, "source_conflicts": conflicts}


def check_duplicates(state: AgentState) -> AgentState:
    if state.get("intent") == "error":
        return {}
    extracted = state.get("extracted") or {}
    session = _session()
    try:
        match = find_blocking_duplicate(
            session,
            title=extracted.get("title"),
            offered_by=extracted.get("offered_by"),
            official_url=extracted.get("official_url"),
            application_url=extracted.get("application_url"),
        )
        if match is None:
            return {"duplicates": []}
        row, reason = match
        detail = duplicate_detail(row, reason)
        item = serialize_opportunity(row).model_dump(mode="json")
        item["match_reasons"] = [reason]
        item["edit_path"] = detail["existing"]["edit_path"]
        return {
            "duplicates": [item],
            "intent": "duplicate_blocked",
            "draft": None,
            "reply": (
                f"{detail['message']} I did not save a new draft. "
                "Open that entry if you want to update it with any new information."
            ),
        }
    finally:
        session.close()


def create_draft(state: AgentState) -> AgentState:
    if state.get("intent") == "error":
        return {}
    extracted = dict(state.get("extracted") or {})
    extracted["status_code"] = "draft"
    extracted["is_verified"] = False
    session = _session()
    dropped: list[str] = []
    try:
        cleaned, dropped = normalise_extracted(extracted)
        payload = OpportunityWrite.model_validate(cleaned)
        row = create_opportunity_row(session, payload, state.get("actor") or "admin")
        draft = serialize_opportunity(row).model_dump(mode="json")
    except Exception as exc:
        return {
            "error": "Could not save the draft.",
            "reply": "Could not save the draft. Check the extracted fields and try again.",
            "intent": "error",
        }
    finally:
        session.close()
    result: AgentState = {"draft": draft, "dropped_fields": dropped}
    notes = []
    conflicts = state.get("source_conflicts") or []
    if conflicts:
        notes.append(
            "The official page and the notes disagreed on "
            + ", ".join(conflicts)
            + ". I kept the official page."
        )
    if dropped:
        notes.append(f"I adjusted or dropped these fields: {', '.join(dropped)}.")
    if notes:
        result["reply"] = " ".join(notes) + " Review the draft before you save it."
    elif state.get("page_text"):
        result["reply"] = "I drafted this from the official page. Review it before you save."
    return result


def await_confirmation(state: AgentState) -> AgentState:
    if state.get("intent") == "error":
        return {"confirmation": None}
    decision = interrupt(
        {
            "type": "confirm_draft",
            "draft": state.get("draft"),
            "extracted": state.get("extracted"),
            "duplicates": state.get("duplicates") or [],
            "prompt": "Review the draft. Save it as a draft, or open it to edit every field. Publishing happens on the review page.",
        }
    )
    if not isinstance(decision, dict):
        decision = {"action": str(decision)}
    return {"decision": decision}


def apply_decision(state: AgentState) -> AgentState:
    if state.get("intent") == "error":
        return {}
    draft = state.get("draft") or {}
    decision = state.get("decision") or {}
    action = str(decision.get("action") or "save_draft")
    edits = decision.get("edits") or {}
    actor = state.get("actor") or "admin"
    opportunity_id = draft.get("id")
    if not opportunity_id:
        return {"reply": "There is no draft to confirm.", "confirmation": None}
    session = _session()
    try:
        if edits:
            row = update_opportunity_row(session, UUID(opportunity_id), OpportunityPatch.model_validate(edits), actor)
            draft = serialize_opportunity(row).model_dump(mode="json")
        # The agent never publishes. Approval happens on the admin review page.
        if draft.get("status", {}).get("code") != "draft":
            row = set_status(session, UUID(opportunity_id), "draft", actor)
            draft = serialize_opportunity(row).model_dump(mode="json")
        reply = f"Saved draft {draft['title']}. Open it on the review page to edit or approve it."
    finally:
        session.close()
    return {"draft": draft, "reply": reply, "confirmation": None}


def run_command(state: AgentState) -> AgentState:
    intent = state.get("intent")
    message = state.get("message") or ""
    actor = state.get("actor") or "admin"
    session = _session()
    try:
        if intent == "search":
            query = re.sub(r"^(search|find)\s+", "", message, flags=re.I).strip()
            rows, total = list_opportunities(
                session,
                OpportunityFilters(published_only=False, active_only=False, include_expired=True, q=query),
                page=1,
                page_size=8,
                sort="title",
            )
            titles = ", ".join(row.title for row in rows) or "no matches"
            return {"reply": f"{total} matches: {titles}", "confirmation": None}
        if intent == "confirm" and state.get("draft"):
            return apply_decision({**state, "decision": {"action": "save_draft"}})
        target = _resolve_target(session, message, state.get("draft"))
        if target is None:
            return {"reply": "Tell me which opportunity to change, by slug or id.", "confirmation": None}
        if intent == "publish_blocked":
            return {
                "reply": "I only save drafts. Approve and publish from the admin review page.",
                "confirmation": None,
            }
        if intent == "archive":
            row = set_status(session, target, "archived", actor)
            return {"reply": f"Archived {row.title}.", "draft": serialize_opportunity(row).model_dump(mode="json")}
        if intent == "update":
            field, value = _parse_update(message)
            if not field:
                return {"reply": "Say which field to update, for example: update summary to ..."}
            row = update_opportunity_row(session, target, OpportunityPatch.model_validate({field: value}), actor)
            return {"reply": f"Updated {field} on {row.title}.", "draft": serialize_opportunity(row).model_dump(mode="json")}
    finally:
        session.close()
    return {"reply": "I could not run that command."}


def help_reply(state: AgentState) -> AgentState:
    if state.get("reply"):
        return {}
    return {
        "reply": (
            "Paste a link, poster text, or photo and I will draft an opportunity. "
            "You can also say search, archive, or update a field. Publishing happens on the review page."
        ),
        "confirmation": None,
    }


def _resolve_target(session, message: str, draft: dict | None) -> UUID | None:
    from sqlalchemy import select
    from beyond_api.models import Opportunity

    match = re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", message, re.I)
    if match:
        return UUID(match.group(0))
    slug_match = re.search(r"\b([a-z0-9]+(?:-[a-z0-9]+)+)\b", message.lower())
    if slug_match:
        row = session.scalar(select(Opportunity).where(Opportunity.slug == slug_match.group(1)))
        if row:
            return row.id
    if draft and draft.get("id"):
        return UUID(draft["id"])
    return None


def _parse_update(message: str) -> tuple[str | None, str | None]:
    match = re.search(r"(?:update|set)\s+([a-z_]+)\s+(?:to|=)\s+(.+)$", message, re.I)
    if not match:
        return None, None
    return match.group(1), match.group(2).strip()


def build_graph(checkpointer):
    graph = StateGraph(AgentState)
    graph.add_node("intake", intake)
    graph.add_node("classify", classify)
    graph.add_node("extract", extract)
    graph.add_node("duplicates", check_duplicates)
    graph.add_node("draft", create_draft)
    graph.add_node("confirm", await_confirmation)
    graph.add_node("apply", apply_decision)
    graph.add_node("command", run_command)
    graph.add_node("help", help_reply)
    graph.add_edge(START, "intake")
    graph.add_conditional_edges(
        "intake",
        lambda state: "help" if state.get("intent") == "error" else "classify",
        {"help": "help", "classify": "classify"},
    )
    graph.add_conditional_edges("classify", route_intent, {"extract": "extract", "command": "command", "help": "help"})
    graph.add_edge("extract", "duplicates")
    graph.add_conditional_edges(
        "duplicates",
        lambda state: "blocked" if state.get("intent") == "duplicate_blocked" else "draft",
        {"blocked": END, "draft": "draft"},
    )
    graph.add_edge("draft", "confirm")
    graph.add_edge("confirm", "apply")
    graph.add_edge("apply", END)
    graph.add_edge("command", END)
    graph.add_edge("help", END)
    return graph.compile(checkpointer=checkpointer)


def public_result(state: dict[str, Any], interrupt_payload: dict[str, Any] | None = None) -> dict[str, Any]:
    confirmation = interrupt_payload or state.get("confirmation")
    return {
        "reply": state.get("reply")
        or (confirmation or {}).get("prompt")
        or "Review the extracted draft.",
        "draft": state.get("draft"),
        "extracted": state.get("extracted"),
        "duplicates": state.get("duplicates") or [],
        "confirmation": confirmation,
        "error": state.get("error"),
        "dropped_fields": state.get("dropped_fields") or [],
        "extracted": state.get("extracted"),
    }


# complete is imported so tests can patch the model module used by extract.
_ = complete
