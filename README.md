# Bouquet LLM MVP

English-only MVP for bouquet recommendation with hard budget and inventory constraints.

## What this implements

- FastAPI backend
- Mock florist inventory dataset generator
- Intent parsing (`prompt -> structured request`) with OpenAI + fallback parser
- Constraint-based bouquet builder (budget + stock)
- Recommendation explanation generator
- Optional image preview endpoint with OpenAI Images API (`gpt-image-1`)

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

API docs:

- `http://127.0.0.1:8000/docs`

Web UI:

- `http://127.0.0.1:8000/`

## Endpoints

- `POST /parse-intent`
- `POST /recommend-bouquet`
- `POST /validate-bouquet`
- `POST /explain-bouquet`
- `POST /generate-preview`
- `GET /health`

## Example request

```bash
curl -X POST http://127.0.0.1:8000/recommend-bouquet \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a romantic pink and white birthday bouquet under 60 dollars",
    "budget": 60,
    "preferred_colors": ["pink", "white"],
    "style": "romantic",
    "size": "medium"
  }'
```

## Notes

- If `OPENAI_API_KEY` is missing, parser and explainer fall back to deterministic local logic.
- If image generation is unavailable, `/generate-preview` returns a safe fallback prompt and `image_url = null`.
- The frontend is English-only and consumes backend endpoints directly.
