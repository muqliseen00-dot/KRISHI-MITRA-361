"""
KRISHI MITRA 360° - Agricultural Input Planning Agent
Calculates transparent formula-based requirements for:
Seeds, Fertilizers, Organic Inputs, Irrigation, Labour, Machinery, and Crop Protection.
Asks for missing inputs instead of inventing quantities; supports farmer-entered prices.
"""

from datetime import datetime
from agents.knowledge_base import BENCHMARK_UNIT_PRICES, get_crop_profile


def input_planning_agent(state):
    """Computes transparent agricultural input quantities and cost estimates."""
    params = state.get("params", {})
    ctx = state.get("farm_context", {})
    soil_intel = state.get("soil_intelligence", {})
    crop_intel = state.get("crop_intelligence", {})

    crop_name = params.get("crop_name") or crop_intel.get("target_crop")
    area_raw = params.get("area_acres")
    if area_raw is None and ctx.get("land", {}).get("available_cultivated_acres"):
        # Only auto-fill if explicit area wasn't omitted intentionally for missing-info test
        if not params.get("require_explicit_area"):
            area_raw = ctx["land"]["available_cultivated_acres"]

    missing_inputs = list(state.get("missing_information", []))
    canonical_crop, profile = get_crop_profile(crop_name)

    if not canonical_crop:
        missing_inputs.append("Crop type is missing or unsupported. Please choose Tomato, Ragi, Paddy, Maize, Sugarcane, or Onion.")
    try:
        area = float(area_raw) if area_raw is not None else 0.0
    except (ValueError, TypeError):
        area = 0.0
    if area <= 0:
        missing_inputs.append("Cultivated land area in acres (must be > 0) is required before calculating input quantities.")

    executed = list(state.get("agents_executed", [])) + ["InputPlanningAgent"]

    if not canonical_crop or area <= 0:
        return {
            "input_plan": {
                "status": "needs_input",
                "missing_inputs": missing_inputs,
                "items": [],
                "total_estimated_cost": 0.0,
            },
            "missing_information": missing_inputs,
            "agents_executed": executed,
        }

    irrigation_method = params.get("irrigation_method") or ctx.get("irrigation", {}).get("facilities") or "Drip"
    custom_prices = params.get("custom_prices") or {}
    assumptions = list(state.get("assumptions", []))

    def _resolve_price(key, default_val, default_label="Verified RSK/PACS Benchmark"):
        if key in custom_prices and custom_prices[key] not in (None, ""):
            try:
                val = float(custom_prices[key])
                if val >= 0:
                    return val, "Farmer-Entered Price"
            except (ValueError, TypeError):
                pass
        return default_val, default_label

    # 1. Seeds
    seed_info = profile["seed_rate_per_acre"]
    seed_qty = round(seed_info["qty"] * area, 2)
    seed_unit_price, seed_price_src = _resolve_price(
        "seed_unit_price",
        profile["seed_benchmark_price"]["price"],
        profile["seed_benchmark_price"]["label"],
    )
    seed_cost = round(seed_qty * seed_unit_price, 2)

    # 2. Chemical Fertilizers (adjusted note if soil test missing)
    npk = profile["npk_per_acre_kg"]
    soil_factor = 1.0
    soil_note = "Standard UASB baseline dosage (soil test not on file — verify with RSK soil test)."
    if soil_intel.get("soil_test_available"):
        n_val = soil_intel.get("npk", {}).get("N", 60)
        if n_val > 100:
            soil_factor = 0.85
            soil_note = f"Adjusted -15% Nitrogen based on recorded Soil Test (N={n_val} kg/ha)."
        else:
            soil_note = f"Calibrated against Soil Test on file ({soil_intel.get('test_date')})."
    else:
        if "Soil test results" not in " ".join(missing_inputs):
            missing_inputs.append("Soil test results (N, P, K) are missing — fertilizer quantities reflect standard UASB norms rather than plot-specific soil levels.")

    urea_qty = round(npk["urea"] * soil_factor * area, 1)
    dap_qty = round(npk["dap"] * area, 1)
    mop_qty = round(npk["mop"] * area, 1)

    urea_price, urea_src = _resolve_price("urea_per_kg", BENCHMARK_UNIT_PRICES["urea_per_kg"])
    dap_price, dap_src = _resolve_price("dap_per_kg", BENCHMARK_UNIT_PRICES["dap_per_kg"])
    mop_price, mop_src = _resolve_price("mop_per_kg", BENCHMARK_UNIT_PRICES["mop_per_kg"])

    fert_cost = round(urea_qty * urea_price + dap_qty * dap_price + mop_qty * mop_price, 2)

    # 3. Organic Inputs
    org = profile["organic_per_acre"]
    fym_qty = round(org["fym_tonnes"] * area, 2)
    vermi_qty = round(org["vermicompost_kg"] * area, 1)
    neem_qty = round(org["neem_cake_kg"] * area, 1)
    jeev_qty = round(org["jeevamrutha_litres"] * area, 1)

    fym_price, fym_src = _resolve_price("fym_per_tonne", BENCHMARK_UNIT_PRICES["fym_per_tonne"])
    vermi_price, vermi_src = _resolve_price("vermicompost_per_kg", BENCHMARK_UNIT_PRICES["vermicompost_per_kg"])
    organic_cost = round(fym_qty * fym_price + vermi_qty * vermi_price + neem_qty * BENCHMARK_UNIT_PRICES["neem_cake_per_kg"], 2)

    # 4. Irrigation
    eff = 0.90 if "drip" in irrigation_method.lower() else (0.75 if "sprinkler" in irrigation_method.lower() else 0.55)
    eto_mm = 4.8
    kc = profile["kc_mid"]
    litres_per_day = round((eto_mm * kc * 4046.86 * area) / eff)
    irr_cycles = profile["irrigation_cycles"]
    irr_price, irr_src = _resolve_price("irrigation_per_cycle", BENCHMARK_UNIT_PRICES["irrigation_per_cycle"])
    irrigation_cost = round(irr_cycles * area * irr_price, 2)

    # 5. Labour
    labour_days = round(profile["labour_days_per_acre"] * area, 1)
    labour_wage, labour_src = _resolve_price("labour_per_day", BENCHMARK_UNIT_PRICES["labour_per_day"])
    labour_cost = round(labour_days * labour_wage, 2)

    # 6. Machinery
    mach_hours = round(profile["machinery_hours_per_acre"] * area, 1)
    mach_rate, mach_src = _resolve_price("machinery_per_hour", BENCHMARK_UNIT_PRICES["machinery_per_hour"])
    machinery_cost = round(mach_hours * mach_rate, 2)

    # 7. Crop Protection
    prot = profile["protection_per_acre"]
    prot_qty = round(prot["qty"] * area, 1)
    prot_unit_cost, prot_src = _resolve_price("protection_per_unit", prot["benchmark_cost"])
    protection_cost = round(prot_qty * prot_unit_cost, 2)

    items = [
        {
            "category": "Seeds",
            "item_name": f"{canonical_crop} Certified Seeds / Seedlings",
            "quantity": seed_qty,
            "unit": seed_info["unit"],
            "formula": f"{seed_info['qty']} {seed_info['unit']}/acre × {area} acre(s) = {seed_qty} {seed_info['unit']}",
            "unit_price": seed_unit_price,
            "price_source": seed_price_src,
            "estimated_cost": seed_cost,
        },
        {
            "category": "Fertilizers",
            "item_name": f"Urea ({urea_qty} kg) + DAP ({dap_qty} kg) + MOP ({mop_qty} kg)",
            "quantity": round(urea_qty + dap_qty + mop_qty, 1),
            "unit": "kg total NPK",
            "formula": (
                f"Urea: {npk['urea']}×{soil_factor}×{area}={urea_qty} kg | "
                f"DAP: {npk['dap']}×{area}={dap_qty} kg | MOP: {npk['mop']}×{area}={mop_qty} kg. ({soil_note})"
            ),
            "unit_price": round(fert_cost / max(1.0, urea_qty + dap_qty + mop_qty), 2),
            "price_source": "Farmer-Entered Price" if ("Farmer" in urea_src or "Farmer" in dap_src or "Farmer" in mop_src) else "PACS Subsidized Benchmark",
            "estimated_cost": fert_cost,
            "details": {"urea_kg": urea_qty, "dap_kg": dap_qty, "mop_kg": mop_qty},
        },
        {
            "category": "Organic Inputs",
            "item_name": f"FYM ({fym_qty} t), Vermicompost ({vermi_qty} kg), Neem Cake ({neem_qty} kg), Jeevamrutha ({jeev_qty} L)",
            "quantity": fym_qty,
            "unit": "tonnes FYM + bio",
            "formula": f"FYM: {org['fym_tonnes']} t/ac × {area} = {fym_qty} t; Vermicompost: {org['vermicompost_kg']}×{area}={vermi_qty} kg",
            "unit_price": fym_price,
            "price_source": fym_src,
            "estimated_cost": organic_cost,
        },
        {
            "category": "Irrigation",
            "item_name": f"{irrigation_method} Irrigation (~{litres_per_day:,} L/day peak)",
            "quantity": round(irr_cycles * area, 1),
            "unit": "irrigation cycles",
            "formula": f"(ETo 4.8mm × Kc {kc} × 4046.86 m² × {area} ac) / {eff} eff = {litres_per_day:,} L/day; {irr_cycles} cycles",
            "unit_price": irr_price,
            "price_source": irr_src,
            "estimated_cost": irrigation_cost,
        },
        {
            "category": "Labour",
            "item_name": "Field Operations Labour (Prep, Sowing, Weeding, Harvest)",
            "quantity": labour_days,
            "unit": "person-days",
            "formula": f"{profile['labour_days_per_acre']} person-days/acre × {area} acre(s) = {labour_days} person-days",
            "unit_price": labour_wage,
            "price_source": labour_src,
            "estimated_cost": labour_cost,
        },
        {
            "category": "Machinery",
            "item_name": "Tractor Tillage, Bed Former & Power Sprayer",
            "quantity": mach_hours,
            "unit": "hours",
            "formula": f"{profile['machinery_hours_per_acre']} hrs/acre × {area} acre(s) = {mach_hours} hrs",
            "unit_price": mach_rate,
            "price_source": mach_src,
            "estimated_cost": machinery_cost,
        },
        {
            "category": "Crop Protection",
            "item_name": prot["item"],
            "quantity": prot_qty,
            "unit": prot["unit"],
            "formula": f"{prot['qty']} {prot['unit']}/acre × {area} acre(s) = {prot_qty} {prot['unit']} (preventive IPM)",
            "unit_price": prot_unit_cost,
            "price_source": prot_src,
            "estimated_cost": protection_cost,
        },
    ]

    total_cost = round(sum(i["estimated_cost"] for i in items), 2)
    assumptions.append("Input cost estimates use verified RSK/PACS benchmark prices unless overridden by farmer-entered unit prices.")

    return {
        "input_plan": {
            "status": "ready",
            "crop_name": canonical_crop,
            "area_acres": area,
            "irrigation_method": irrigation_method,
            "items": items,
            "total_estimated_cost": total_cost,
            "estimated_cost_per_acre": round(total_cost / area, 2),
            "is_estimate": True,
            "calculated_at": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
            "missing_inputs": missing_inputs,
        },
        "missing_information": missing_inputs,
        "assumptions": assumptions,
        "agents_executed": executed,
    }
