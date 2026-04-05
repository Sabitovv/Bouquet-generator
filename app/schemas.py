from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class BouquetSize(str, Enum):
    small = "small"
    medium = "medium"
    large = "large"


class FlowerItem(BaseModel):
    id: str
    name: str
    color_family: str
    stem_price: float
    stock_qty: int
    season: list[str]
    style_tags: list[str]
    occasion_tags: list[str]


class MaterialItem(BaseModel):
    id: str
    name: str
    unit_price: float
    stock_qty: int
    kind: Literal["wrapping", "ribbon", "addon"]


class InventoryData(BaseModel):
    flowers: list[FlowerItem]
    materials: list[MaterialItem]


class ParseIntentRequest(BaseModel):
    prompt: str = Field(..., min_length=3)


class BouquetRequest(BaseModel):
    prompt: str | None = None
    occasion: str | None = None
    budget: float = Field(..., gt=0)
    preferred_colors: list[str] = Field(default_factory=list)
    style: str | None = None
    size: BouquetSize = BouquetSize.medium
    must_have: list[str] = Field(default_factory=list)
    exclude: list[str] = Field(default_factory=list)


class ParsedIntent(BaseModel):
    occasion: str
    budget: float
    preferred_colors: list[str]
    style: str
    size: BouquetSize
    must_have: list[str]
    exclude: list[str]


class BouquetLine(BaseModel):
    flower_id: str
    flower_name: str
    qty: int
    unit_price: float
    line_total: float


class MaterialLine(BaseModel):
    material_id: str
    material_name: str
    qty: int
    unit_price: float
    line_total: float


class ConstraintCheck(BaseModel):
    passed: bool
    errors: list[str] = Field(default_factory=list)


class BouquetOption(BaseModel):
    option_type: Literal["budget-safe", "balanced", "premium-within-budget"]
    bouquet_name: str
    items: list[BouquetLine]
    materials: list[MaterialLine]
    total_price: float
    target_budget: float
    used_colors: list[str]
    reason: str
    constraint_check: ConstraintCheck


class RecommendResponse(BaseModel):
    request: ParsedIntent
    options: list[BouquetOption]


class ValidateRequest(BaseModel):
    option: BouquetOption


class ExplainRequest(BaseModel):
    request: ParsedIntent
    option: BouquetOption


class ExplainResponse(BaseModel):
    explanation: str


class PreviewRequest(BaseModel):
    request: ParsedIntent
    option: BouquetOption


class PreviewResponse(BaseModel):
    image_url: str | None
    prompt_used: str
    status: Literal["generated", "fallback"]
