from __future__ import annotations

import json
import re
from typing import Any

from openai import OpenAI

from app.config import settings
from app.schemas import BouquetSize, ParsedIntent

KNOWN_COLORS = ["red", "white", "pink", "yellow", "orange", "blue", "green", "purple"]
KNOWN_STYLES = ["romantic", "minimal", "elegant", "vibrant", "luxury", "modern", "soft", "classic"]
KNOWN_OCCASIONS = ["birthday", "anniversary", "wedding", "valentine", "thank_you", "congratulations", "sympathy"]


def _extract_budget(prompt: str, default_budget: float = 60.0) -> float:
    m = re.search(r"(?:under|below|budget|for)?\s*\$?\s*(\d+(?:\.\d+)?)", prompt.lower())
    if not m:
        return default_budget
    value = float(m.group(1))
    return max(10.0, value)


def _extract_size(prompt: str) -> BouquetSize:
    text = prompt.lower()
    if "large" in text or "big" in text:
        return BouquetSize.large
    if "small" in text or "mini" in text:
        return BouquetSize.small
    return BouquetSize.medium


def _fallback_parse(prompt: str, budget_hint: float | None = None) -> ParsedIntent:
    text = prompt.lower()
    colors = [c for c in KNOWN_COLORS if c in text]
    style = next((s for s in KNOWN_STYLES if s in text), "elegant")
    occasion = next((o for o in KNOWN_OCCASIONS if o.replace("_", " ") in text or o in text), "birthday")
    return ParsedIntent(
        occasion=occasion,
        budget=budget_hint if budget_hint else _extract_budget(prompt),
        preferred_colors=colors,
        style=style,
        size=_extract_size(prompt),
        must_have=[],
        exclude=[],
    )


def parse_intent(prompt: str, budget_hint: float | None = None) -> ParsedIntent:
    if not settings.openai_api_key:
        return _fallback_parse(prompt, budget_hint)

    client = OpenAI(api_key=settings.openai_api_key)
    system = (
        "Extract bouquet request as JSON with keys: occasion, budget, preferred_colors, "
        "style, size, must_have, exclude. Use only English. "
        "Size must be one of: small, medium, large. "
        "If budget is missing, set 60."
    )

    try:
        resp = client.chat.completions.create(
            model=settings.openai_parse_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        raw = resp.choices[0].message.content or "{}"
        payload: dict[str, Any] = json.loads(raw)
        if budget_hint is not None:
            payload["budget"] = budget_hint
        if "size" not in payload:
            payload["size"] = "medium"
        if "preferred_colors" not in payload:
            payload["preferred_colors"] = []
        if "must_have" not in payload:
            payload["must_have"] = []
        if "exclude" not in payload:
            payload["exclude"] = []
        if "style" not in payload:
            payload["style"] = "elegant"
        if "occasion" not in payload:
            payload["occasion"] = "birthday"
        return ParsedIntent.model_validate(payload)
    except Exception:
        return _fallback_parse(prompt, budget_hint)
