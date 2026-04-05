from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.schemas import (
    BouquetRequest,
    ExplainRequest,
    ExplainResponse,
    ParseIntentRequest,
    ParsedIntent,
    PreviewRequest,
    PreviewResponse,
    RecommendResponse,
    ValidateRequest,
)
from app.services.explainer import explain_option
from app.services.mock_data import load_inventory
from app.services.nlp import parse_intent
from app.services.preview import generate_preview
from app.services.recommender import build_options, validate_option

app = FastAPI(title="Bouquet LLM MVP", version="0.1.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def root() -> FileResponse:
    return FileResponse("app/static/index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse-intent", response_model=ParsedIntent)
def parse_intent_endpoint(payload: ParseIntentRequest) -> ParsedIntent:
    return parse_intent(payload.prompt)


@app.post("/recommend-bouquet", response_model=RecommendResponse)
def recommend_bouquet(payload: BouquetRequest) -> RecommendResponse:
    inventory = load_inventory(settings.data_file)

    if payload.prompt:
        intent = parse_intent(payload.prompt, budget_hint=payload.budget)
        if payload.preferred_colors:
            intent.preferred_colors = payload.preferred_colors
        if payload.style:
            intent.style = payload.style
        if payload.occasion:
            intent.occasion = payload.occasion
        if payload.must_have:
            intent.must_have = payload.must_have
        if payload.exclude:
            intent.exclude = payload.exclude
        if payload.size:
            intent.size = payload.size
        intent.budget = payload.budget
    else:
        intent = ParsedIntent(
            occasion=payload.occasion or "birthday",
            budget=payload.budget,
            preferred_colors=payload.preferred_colors,
            style=payload.style or "elegant",
            size=payload.size,
            must_have=payload.must_have,
            exclude=payload.exclude,
        )

    options = build_options(intent, inventory)
    return RecommendResponse(request=intent, options=options)


@app.post("/validate-bouquet")
def validate_bouquet(payload: ValidateRequest):
    inventory = load_inventory(settings.data_file)
    result = validate_option(payload.option, inventory)
    return result


@app.post("/explain-bouquet", response_model=ExplainResponse)
def explain_bouquet(payload: ExplainRequest) -> ExplainResponse:
    explanation = explain_option(payload.request, payload.option)
    return ExplainResponse(explanation=explanation)


@app.post("/generate-preview", response_model=PreviewResponse)
def generate_bouquet_preview(payload: PreviewRequest) -> PreviewResponse:
    return generate_preview(payload.request, payload.option)
