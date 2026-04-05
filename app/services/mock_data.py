from __future__ import annotations

import json
from pathlib import Path

from app.schemas import InventoryData


def _default_inventory() -> dict:
    flowers = [
        {
            "id": "f_rose_red",
            "name": "Red Rose",
            "color_family": "red",
            "stem_price": 3.5,
            "stock_qty": 120,
            "season": ["all"],
            "style_tags": ["romantic", "classic", "luxury"],
            "occasion_tags": ["anniversary", "birthday", "valentine"],
        },
        {
            "id": "f_rose_white",
            "name": "White Rose",
            "color_family": "white",
            "stem_price": 3.4,
            "stock_qty": 80,
            "season": ["all"],
            "style_tags": ["minimal", "elegant", "wedding"],
            "occasion_tags": ["wedding", "birthday", "congratulations"],
        },
        {
            "id": "f_peony_pink",
            "name": "Pink Peony",
            "color_family": "pink",
            "stem_price": 5.8,
            "stock_qty": 45,
            "season": ["spring", "summer"],
            "style_tags": ["soft", "romantic", "premium"],
            "occasion_tags": ["birthday", "wedding", "mother_day"],
        },
        {
            "id": "f_tulip_yellow",
            "name": "Yellow Tulip",
            "color_family": "yellow",
            "stem_price": 2.1,
            "stock_qty": 150,
            "season": ["spring"],
            "style_tags": ["bright", "playful", "minimal"],
            "occasion_tags": ["birthday", "thank_you", "congratulations"],
        },
        {
            "id": "f_tulip_white",
            "name": "White Tulip",
            "color_family": "white",
            "stem_price": 2.2,
            "stock_qty": 130,
            "season": ["spring"],
            "style_tags": ["minimal", "clean", "wedding"],
            "occasion_tags": ["wedding", "birthday", "sympathy"],
        },
        {
            "id": "f_lily_orange",
            "name": "Orange Lily",
            "color_family": "orange",
            "stem_price": 4.2,
            "stock_qty": 50,
            "season": ["summer", "autumn"],
            "style_tags": ["vibrant", "dramatic"],
            "occasion_tags": ["birthday", "congratulations"],
        },
        {
            "id": "f_lily_white",
            "name": "White Lily",
            "color_family": "white",
            "stem_price": 4.0,
            "stock_qty": 65,
            "season": ["all"],
            "style_tags": ["elegant", "formal", "wedding"],
            "occasion_tags": ["wedding", "sympathy"],
        },
        {
            "id": "f_carnation_pink",
            "name": "Pink Carnation",
            "color_family": "pink",
            "stem_price": 1.9,
            "stock_qty": 180,
            "season": ["all"],
            "style_tags": ["soft", "budget", "classic"],
            "occasion_tags": ["birthday", "mother_day", "thank_you"],
        },
        {
            "id": "f_chrysanthemum_white",
            "name": "White Chrysanthemum",
            "color_family": "white",
            "stem_price": 1.8,
            "stock_qty": 140,
            "season": ["autumn", "all"],
            "style_tags": ["minimal", "budget", "clean"],
            "occasion_tags": ["sympathy", "thank_you", "birthday"],
        },
        {
            "id": "f_gerbera_red",
            "name": "Red Gerbera",
            "color_family": "red",
            "stem_price": 2.4,
            "stock_qty": 100,
            "season": ["all"],
            "style_tags": ["playful", "bright"],
            "occasion_tags": ["birthday", "congratulations"],
        },
        {
            "id": "f_gerbera_pink",
            "name": "Pink Gerbera",
            "color_family": "pink",
            "stem_price": 2.4,
            "stock_qty": 90,
            "season": ["all"],
            "style_tags": ["soft", "playful"],
            "occasion_tags": ["birthday", "thank_you"],
        },
        {
            "id": "f_hydrangea_blue",
            "name": "Blue Hydrangea",
            "color_family": "blue",
            "stem_price": 6.4,
            "stock_qty": 35,
            "season": ["summer"],
            "style_tags": ["premium", "cool-tone", "modern"],
            "occasion_tags": ["wedding", "birthday"],
        },
        {
            "id": "f_hydrangea_white",
            "name": "White Hydrangea",
            "color_family": "white",
            "stem_price": 6.1,
            "stock_qty": 40,
            "season": ["summer"],
            "style_tags": ["premium", "elegant"],
            "occasion_tags": ["wedding", "anniversary"],
        },
        {
            "id": "f_eucalyptus_green",
            "name": "Eucalyptus",
            "color_family": "green",
            "stem_price": 1.5,
            "stock_qty": 220,
            "season": ["all"],
            "style_tags": ["filler", "modern", "minimal"],
            "occasion_tags": ["all"],
        },
        {
            "id": "f_babybreath_white",
            "name": "Baby's Breath",
            "color_family": "white",
            "stem_price": 1.2,
            "stock_qty": 260,
            "season": ["all"],
            "style_tags": ["filler", "romantic", "wedding"],
            "occasion_tags": ["wedding", "birthday", "anniversary"],
        },
    ]

    materials = [
        {"id": "m_wrap_kraft", "name": "Kraft Wrapping", "unit_price": 2.5, "stock_qty": 200, "kind": "wrapping"},
        {"id": "m_wrap_satin", "name": "Satin Wrapping", "unit_price": 4.0, "stock_qty": 90, "kind": "wrapping"},
        {"id": "m_ribbon_white", "name": "White Ribbon", "unit_price": 0.8, "stock_qty": 320, "kind": "ribbon"},
        {"id": "m_ribbon_red", "name": "Red Ribbon", "unit_price": 0.8, "stock_qty": 280, "kind": "ribbon"},
        {"id": "m_addon_card", "name": "Message Card", "unit_price": 1.2, "stock_qty": 300, "kind": "addon"},
    ]

    return {"flowers": flowers, "materials": materials}


def ensure_mock_data(file_path: str) -> None:
    path = Path(file_path)
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(_default_inventory(), f, indent=2)


def load_inventory(file_path: str) -> InventoryData:
    ensure_mock_data(file_path)
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return InventoryData.model_validate(data)
