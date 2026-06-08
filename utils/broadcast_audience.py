"""Parse and normalize broadcast audience type/meta from FSM or DB."""
from __future__ import annotations

import json
from typing import Any


def parse_audience_meta_raw(raw: Any) -> dict:
    """Parse audience_meta from FSM value, DB text, or dict."""
    if raw is None:
        return {}
    if isinstance(raw, dict):
        return dict(raw)
    if isinstance(raw, str):
        text = raw.strip()
        if not text:
            return {}
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def parse_fsm_audience(data: dict) -> tuple[str, dict]:
    """Read bc_audience_type / bc_audience_meta from FSM data."""
    aud_type = data.get("bc_audience_type") or "all"
    aud_meta = parse_audience_meta_raw(data.get("bc_audience_meta"))
    # Redundant top-level keys guard against partial FSM merges in Redis
    if data.get("bc_filter") and not aud_meta.get("filter"):
        aud_meta["filter"] = data["bc_filter"]
    if data.get("bc_user_ids") and not aud_meta.get("user_ids"):
        aud_meta["user_ids"] = data["bc_user_ids"]
    return normalize_audience(aud_type, aud_meta)


def normalize_audience(audience_type: str, audience_meta: dict | None) -> tuple[str, dict]:
    """
    Ensure audience_type matches meta keys.
    If meta has filter -> group; if user_ids -> specific.
    """
    meta = dict(audience_meta or {})
    filt = meta.get("filter")
    user_ids = meta.get("user_ids")

    if filt:
        return "group", meta
    if user_ids:
        return "specific", meta
    if audience_type == "group" and not filt:
        return "group", meta
    if audience_type in ("all", "group", "specific"):
        return audience_type, meta
    return "all", meta


def audience_meta_for_db(audience_meta: dict | None) -> str:
    return json.dumps(audience_meta or {}, ensure_ascii=False)
