"""Fetch and normalize explicit free model variants from OpenRouter's public catalog."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any
from urllib.request import Request, urlopen

CATALOG_URL = "https://openrouter.ai/api/v1/models"
SOURCE_URL = "https://openrouter.ai/docs/limits"


def _zero_price(value: Any) -> bool:
    try:
        return float(value) == 0.0
    except (TypeError, ValueError):
        return False


def normalize_catalog(payload: dict[str, Any], checked_at: str | None = None) -> dict[str, Any]:
    """Keep only IDs explicitly marked with the :free suffix and zero token prices."""
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ValueError("catalog response must be an object with a data array")
    timestamp = checked_at or datetime.now(timezone.utc).isoformat()
    records = []
    for row in payload["data"]:
        if not isinstance(row, dict):
            continue
        model_id = row.get("id")
        pricing = row.get("pricing") or {}
        if not isinstance(model_id, str) or not model_id.endswith(":free"):
            continue
        if not (_zero_price(pricing.get("prompt")) and _zero_price(pricing.get("completion"))):
            continue
        context_length = row.get("context_length")
        records.append({
            "id": model_id,
            "name": row.get("name") if isinstance(row.get("name"), str) else model_id,
            "context_length": context_length if isinstance(context_length, int) else None,
            "pricing": {"prompt": pricing.get("prompt"), "completion": pricing.get("completion")},
            "classification": "explicit_free_variant_zero_listed_token_price",
            "catalog_source": CATALOG_URL,
            "rate_limit_source": SOURCE_URL,
            "checked_at_utc": timestamp,
        })
    records.sort(key=lambda item: item["id"].casefold())
    return {
        "schema_version": 1,
        "provider": "OpenRouter",
        "catalog_url": CATALOG_URL,
        "checked_at_utc": timestamp,
        "record_count": len(records),
        "models": records,
        "scope_note": "This is a point-in-time public catalog snapshot. Zero listed token prices and a :free suffix do not guarantee availability, quality, or a fixed quota; provider and account limits can change.",
    }


def fetch_catalog(timeout: float = 20.0) -> dict[str, Any]:
    request = Request(CATALOG_URL, headers={"User-Agent": "free-model-radar/0.1.0"})
    with urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"catalog returned HTTP {response.status}")
        raw = response.read(20_000_001)
    if len(raw) > 20_000_000:
        raise RuntimeError("catalog response exceeded the 20 MB safety limit")
    try:
        payload = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError("catalog returned invalid JSON") from exc
    return normalize_catalog(payload)


def freshness_hours(snapshot: dict[str, Any], now: datetime | None = None) -> float:
    checked = datetime.fromisoformat(snapshot["checked_at_utc"].replace("Z", "+00:00"))
    current = now or datetime.now(timezone.utc)
    return max(0.0, (current - checked).total_seconds() / 3600)
