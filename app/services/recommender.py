from __future__ import annotations

from collections import defaultdict

from app.schemas import (
    BouquetLine,
    BouquetOption,
    BouquetSize,
    ConstraintCheck,
    FlowerItem,
    InventoryData,
    MaterialItem,
    MaterialLine,
    ParsedIntent,
)

SIZE_TO_STEMS = {
    BouquetSize.small: 9,
    BouquetSize.medium: 15,
    BouquetSize.large: 21,
}


def _flower_score(flower: FlowerItem, intent: ParsedIntent) -> float:
    score = 0.0
    if flower.color_family in intent.preferred_colors:
        score += 3.0
    if intent.style.lower() in [s.lower() for s in flower.style_tags]:
        score += 2.5
    if intent.occasion.lower() in [o.lower() for o in flower.occasion_tags] or "all" in [o.lower() for o in flower.occasion_tags]:
        score += 2.0
    if "filler" in [s.lower() for s in flower.style_tags]:
        score += 0.5
    if any(x.lower() in flower.name.lower() for x in intent.must_have):
        score += 4.0
    if any(x.lower() in flower.name.lower() for x in intent.exclude):
        score -= 10.0
    score += max(0.1, 3.0 - (flower.stem_price / 2.5))
    return score


def _pick_materials(intent: ParsedIntent, materials: list[MaterialItem], mode: str) -> list[MaterialLine]:
    wrapping = [m for m in materials if m.kind == "wrapping" and m.stock_qty > 0]
    ribbon = [m for m in materials if m.kind == "ribbon" and m.stock_qty > 0]
    addon = [m for m in materials if m.kind == "addon" and m.stock_qty > 0]

    wrapping = sorted(wrapping, key=lambda x: x.unit_price)
    ribbon = sorted(ribbon, key=lambda x: x.unit_price)

    if mode == "premium-within-budget" and len(wrapping) > 1:
        wrap = wrapping[-1]
    else:
        wrap = wrapping[0] if wrapping else None

    lines: list[MaterialLine] = []
    if wrap:
        lines.append(
            MaterialLine(
                material_id=wrap.id,
                material_name=wrap.name,
                qty=1,
                unit_price=wrap.unit_price,
                line_total=round(wrap.unit_price, 2),
            )
        )

    if ribbon:
        r = ribbon[0]
        lines.append(
            MaterialLine(
                material_id=r.id,
                material_name=r.name,
                qty=1,
                unit_price=r.unit_price,
                line_total=round(r.unit_price, 2),
            )
        )

    if addon and mode != "budget-safe":
        a = addon[0]
        lines.append(
            MaterialLine(
                material_id=a.id,
                material_name=a.name,
                qty=1,
                unit_price=a.unit_price,
                line_total=round(a.unit_price, 2),
            )
        )
    return lines


def _material_total(lines: list[MaterialLine]) -> float:
    return round(sum(m.line_total for m in lines), 2)


def _build_single_option(intent: ParsedIntent, inventory: InventoryData, mode: str) -> BouquetOption:
    target_stems = SIZE_TO_STEMS[intent.size]
    budget_target = intent.budget
    if mode == "budget-safe":
        budget_target = round(intent.budget * 0.85, 2)
    elif mode == "premium-within-budget":
        budget_target = round(intent.budget * 0.99, 2)

    materials = _pick_materials(intent, inventory.materials, mode)
    budget_for_flowers = max(0.0, budget_target - _material_total(materials))

    candidates = [f for f in inventory.flowers if f.stock_qty > 0]
    candidates = [
        f
        for f in candidates
        if not any(ex.lower() in f.name.lower() for ex in intent.exclude)
    ]
    candidates = sorted(candidates, key=lambda f: _flower_score(f, intent), reverse=True)

    if mode == "budget-safe":
        candidates = sorted(candidates, key=lambda f: f.stem_price)
    elif mode == "premium-within-budget":
        candidates = sorted(candidates, key=lambda f: (_flower_score(f, intent), f.stem_price), reverse=True)

    pool_size = {"budget-safe": 5, "balanced": 6, "premium-within-budget": 7}[mode]
    must_have_ids = [
        f.id for f in candidates if any(mh.lower() in f.name.lower() for mh in intent.must_have)
    ]
    trimmed = candidates[:pool_size]
    for f in candidates:
        if f.id in must_have_ids and f not in trimmed:
            trimmed = trimmed[:-1] + [f]
    candidates = trimmed

    selected: dict[str, int] = defaultdict(int)
    spent = 0.0
    stems = 0
    idx = 0
    max_iterations = 1000

    while stems < target_stems and max_iterations > 0 and candidates:
        max_iterations -= 1
        flower = candidates[idx % len(candidates)]
        idx += 1

        if selected[flower.id] >= flower.stock_qty:
            continue
        if spent + flower.stem_price > budget_for_flowers:
            continue

        selected[flower.id] += 1
        spent += flower.stem_price
        stems += 1

        if len(selected) >= 4 and stems >= target_stems:
            break

        if idx > len(candidates) * 3 and stems == 0:
            break

    lines: list[BouquetLine] = []
    used_colors: set[str] = set()
    flower_lookup = {f.id: f for f in inventory.flowers}
    for flower_id, qty in selected.items():
        if qty <= 0:
            continue
        f = flower_lookup[flower_id]
        used_colors.add(f.color_family)
        line_total = round(qty * f.stem_price, 2)
        lines.append(
            BouquetLine(
                flower_id=f.id,
                flower_name=f.name,
                qty=qty,
                unit_price=f.stem_price,
                line_total=line_total,
            )
        )

    total = round(sum(l.line_total for l in lines) + _material_total(materials), 2)
    errors = []
    if total > intent.budget:
        errors.append("Total price exceeds user budget.")
    if not lines:
        errors.append("No feasible bouquet composition for given budget and constraints.")

    for line in lines:
        stock = flower_lookup[line.flower_id].stock_qty
        if line.qty > stock:
            errors.append(f"Insufficient stock for {line.flower_name}.")

    check = ConstraintCheck(passed=len(errors) == 0, errors=errors)

    mode_reason = {
        "budget-safe": "Lower-cost composition with high feasibility margin.",
        "balanced": "Balanced match between style, colors, and budget.",
        "premium-within-budget": "Higher-end composition while staying within your budget.",
    }

    return BouquetOption(
        option_type=mode,  # type: ignore[arg-type]
        bouquet_name=f"{intent.style.title()} {intent.occasion.title()} Bouquet",
        items=sorted(lines, key=lambda x: x.line_total, reverse=True),
        materials=materials,
        total_price=total,
        target_budget=intent.budget,
        used_colors=sorted(used_colors),
        reason=mode_reason[mode],
        constraint_check=check,
    )


def build_options(intent: ParsedIntent, inventory: InventoryData) -> list[BouquetOption]:
    modes = ["budget-safe", "balanced", "premium-within-budget"]
    return [_build_single_option(intent, inventory, mode) for mode in modes]


def validate_option(option: BouquetOption, inventory: InventoryData) -> ConstraintCheck:
    flower_lookup = {f.id: f for f in inventory.flowers}
    material_lookup = {m.id: m for m in inventory.materials}
    errors: list[str] = []

    computed_total = 0.0
    for line in option.items:
        computed_total += round(line.qty * line.unit_price, 2)
        if line.flower_id not in flower_lookup:
            errors.append(f"Unknown flower id: {line.flower_id}")
            continue
        if line.qty > flower_lookup[line.flower_id].stock_qty:
            errors.append(f"Flower out of stock: {line.flower_name}")

    for mat in option.materials:
        computed_total += round(mat.qty * mat.unit_price, 2)
        if mat.material_id not in material_lookup:
            errors.append(f"Unknown material id: {mat.material_id}")
            continue
        if mat.qty > material_lookup[mat.material_id].stock_qty:
            errors.append(f"Material out of stock: {mat.material_name}")

    computed_total = round(computed_total, 2)
    if computed_total > option.target_budget:
        errors.append("Computed total exceeds target budget.")
    if abs(computed_total - option.total_price) > 0.01:
        errors.append("Total price mismatch in payload.")

    return ConstraintCheck(passed=len(errors) == 0, errors=errors)
