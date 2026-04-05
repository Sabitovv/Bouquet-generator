from __future__ import annotations

import json

from openai import OpenAI

from app.config import settings
from app.schemas import BouquetOption, ParsedIntent


def _fallback_explanation(intent: ParsedIntent, option: BouquetOption) -> str:
    lines = ", ".join(f"{i.qty}x {i.flower_name}" for i in option.items)
    colors = ", ".join(option.used_colors) if option.used_colors else "mixed tones"
    return (
        f"This {intent.style} bouquet is designed for {intent.occasion}. "
        f"It uses {lines} with {colors} palette and stays within your ${intent.budget:.2f} budget. "
        f"Total: ${option.total_price:.2f}."
    )


def explain_option(intent: ParsedIntent, option: BouquetOption) -> str:
    if not settings.openai_api_key:
        return _fallback_explanation(intent, option)

    client = OpenAI(api_key=settings.openai_api_key)
    payload = {
        "request": intent.model_dump(),
        "option": option.model_dump(),
    }
    try:
        resp = client.chat.completions.create(
            model=settings.openai_explain_model,
            temperature=0.6,
            messages=[
                {
                    "role": "system",
                    "content": "Write a concise English explanation (3-5 sentences). Mention style fit, color logic, and budget confidence.",
                },
                {"role": "user", "content": json.dumps(payload)},
            ],
        )
        text = resp.choices[0].message.content
        if not text:
            return _fallback_explanation(intent, option)
        return text.strip()
    except Exception:
        return _fallback_explanation(intent, option)
