from __future__ import annotations

from openai import OpenAI

from app.config import settings
from app.schemas import BouquetOption, ParsedIntent, PreviewResponse


def build_preview_prompt(intent: ParsedIntent, option: BouquetOption) -> str:
    flowers = ", ".join(f"{i.qty} {i.flower_name}" for i in option.items)
    colors = ", ".join(option.used_colors) if option.used_colors else "balanced colors"
    return (
        "Photorealistic bouquet product photo, florist studio lighting, "
        f"style: {intent.style}, occasion: {intent.occasion}, size: {intent.size.value}, "
        f"color palette: {colors}, composition: {flowers}, elegant wrapping, high detail"
    )


def generate_preview(intent: ParsedIntent, option: BouquetOption) -> PreviewResponse:
    prompt = build_preview_prompt(intent, option)

    if not settings.openai_api_key:
        return PreviewResponse(image_url=None, prompt_used=prompt, status="fallback")

    try:
        client = OpenAI(api_key=settings.openai_api_key)
        result = client.images.generate(model=settings.openai_image_model, prompt=prompt, size="1024x1024")
        image_url = None
        if result.data and len(result.data) > 0:
            image_url = result.data[0].url
        if image_url:
            return PreviewResponse(image_url=image_url, prompt_used=prompt, status="generated")
        return PreviewResponse(image_url=None, prompt_used=prompt, status="fallback")
    except Exception:
        return PreviewResponse(image_url=None, prompt_used=prompt, status="fallback")
