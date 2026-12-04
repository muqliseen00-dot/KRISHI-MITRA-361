"""
KRISHI MITRA 360° - Smart Crop Planning Agent
Builds practical crop calendars, identifies missing information, assesses weather risks,
presents alternative cultivation scenarios, and produces human-approvable tasks.
Does not recommend crops based on unsupported predictions.
"""

from datetime import date, datetime, timedelta
from agents.knowledge_base import CROP_AGRONOMIC_PROFILES, BENCHMARK_UNIT_PRICES, get_crop_profile


def _parse_date(val):
    if isinstance(val, date):
        return val
    if isinstance(val, str) and val.strip():
        try:
            return datetime.strptime(val.strip()[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
    return None


def farm_planning_agent(state):
    """Generates a comprehensive, transparent crop plan & suggested task calendar."""
    params = state.get("params", {})
    ctx = state.get("farm_context", {})
    crop_intel = state.get("crop_intelligence", {})
    weather_intel = state.get("weather_intelligence", {})
    soil_intel = state.get("soil_intelligence", {})

    land_ctx = ctx.get("land", {})
    total_land = land_ctx.get("total_land_acres")
    avail_land = land_ctx.get("available_cultivated_acres")
    requested_area = params.get("area_acres")

    missing = list(state.get("missing_information", []))
    assumptions = list(state.get("assumptions", []))

    crop_name = params.get("crop_name") or crop_intel.get("target_crop")
    canonical_crop, crop_profile = get_crop_profile(crop_name)

    if not canonical_crop:
        # Use top recommendation from CropIntelligence if farmer asked broadly
        top_recs = crop_intel.get("top_recommendations", [])
        if top_recs:
            canonical_crop, crop_profile = get_crop_profile(top_recs[0]["id"])
            assumptions.append(
                f"No specific crop provided; evaluated '{canonical_crop}' as highest-scoring UASB/ICAR match for your soil & season."
            )
        else:
            canonical_crop, crop_profile = "Ragi", CROP_AGRONOMIC_PROFILES["Ragi"]
            missing.append("Target crop was not specified.")

    area_acres = float(requested_area) if requested_area else (float(avail_land) if avail_land else 1.0)
    if not requested_area and not avail_land:
        missing.append("Cultivated land area (acres) not provided; defaulted preview to 1.0 acre.")
    elif total_land and area_acres > total_land:
        assumptions.append(f"Requested {area_acres} acres exceeds recorded landholding ({total_land} acres); verify plot allocation.")

    sowing_date = _parse_date(params.get("sowing_date"))
    sowing_missing = False
    if not sowing_date:
        # Check if active crop record already has sowing date
        for ac in ctx.get("crops", {}).get("active_crops", []):
            if canonical_crop.lower() in ac["crop_name"].lower() and ac.get("sowing_date"):
                sowing_date = _parse_date(ac["sowing_date"])
                break
    if not sowing_date:
        sowing_date = date.today() + timedelta(days=7)
        sowing_missing = True
        missing.append("Exact sowing/transplanting date was not provided; calendar dates are anchored tentatively to 7 days from today.")

    variety = params.get("variety")
    if not variety:
        variety = crop_profile["recommended_varieties"][0]
        missing.append(f"Crop variety not specified; referenced UASB-recommended '{variety}'.")

    season = params.get("season") or crop_intel.get("evaluated_season") or "Kharif"
    irrigation_method = params.get("irrigation_method") or ctx.get("irrigation", {}).get("facilities") or "Drip"

    # Build practical crop activity calendar & suggested tasks
    proposed_activities = []
    suggested_tasks = []
    weather_data = weather_intel.get("weather", {})
    rain_prob = weather_data.get("rain_prob", 0)

    for offset_days, title, task_type, priority, reason, evidence in crop_profile["activity_offsets"]:
        act_date = sowing_date + timedelta(days=offset_days)
        # Adjust reason if weather affects near-term activities
        weather_note = ""
        if abs((act_date - date.today()).days) <= 5 and rain_prob >= 60:
            if task_type in ("Sowing", "Nutrient Management", "Harvest Preparation"):
                weather_note = f" [Weather Alert: {rain_prob}% rain forecast — verify dry window before field work.]"

        full_reason = f"{reason}{weather_note}"
        activity = {
            "task_name": title,
            "crop": canonical_crop,
            "task_type": task_type,
            "suggested_date": act_date.strftime("%Y-%m-%d"),
            "day_offset": offset_days,
            "priority": priority,
            "reason": full_reason,
            "evidence_source": evidence,
            "status": "Suggested",
            "approval_required": True,
        }
        proposed_activities.append(activity)
        suggested_tasks.append({
            "title": title,
            "crop": canonical_crop,
            "task_type": task_type,
            "due_date": act_date.strftime("%Y-%m-%d"),
            "priority": priority,
            "reason": full_reason,
            "evidence_source": evidence,
            "status": "Suggested",
            "approval_required": True,
        })

    # If soil test is missing, ensure Soil Testing task is explicitly included
    if not soil_intel.get("soil_test_available"):
        test_date = min(date.today() + timedelta(days=2), sowing_date - timedelta(days=1))
        has_soil_task = any(a["task_type"] == "Soil Testing" for a in proposed_activities)
        if not has_soil_task:
            soil_task = {
                "task_name": "Collect Soil Sample & Submit to RSK / Soil Health Lab",
                "crop": canonical_crop,
                "task_type": "Soil Testing",
                "suggested_date": test_date.strftime("%Y-%m-%d"),
                "day_offset": (test_date - sowing_date).days,
                "priority": "High",
                "reason": "No recent soil test results found in Farm Memory. Soil testing prevents over/under-fertilization.",
                "evidence_source": "ICAR Soil Health Card Protocol",
                "status": "Suggested",
                "approval_required": True,
            }
            proposed_activities.insert(0, soil_task)
            suggested_tasks.insert(0, {
                "title": soil_task["task_name"],
                "crop": canonical_crop,
                "task_type": "Soil Testing",
                "due_date": soil_task["suggested_date"],
                "priority": "High",
                "reason": soil_task["reason"],
                "evidence_source": soil_task["evidence_source"],
                "status": "Suggested",
                "approval_required": True,
            })

    # Important Dates
    harvest_est_date = sowing_date + timedelta(days=crop_profile["duration_days"])
    important_dates = [
        {"milestone": "Land Preparation & FYM Mixing", "date": (sowing_date - timedelta(days=7)).strftime("%Y-%m-%d")},
        {"milestone": "Target Sowing / Transplanting Date", "date": sowing_date.strftime("%Y-%m-%d")},
        {"milestone": "Mid-Season Nutrient & Pest Check", "date": (sowing_date + timedelta(days=30)).strftime("%Y-%m-%d")},
        {"milestone": "Indicative Harvest Window Start", "date": harvest_est_date.strftime("%Y-%m-%d")},
    ]

    # Estimated Input Preview & Indicative Expense Breakdown
    seed_qty = round(crop_profile["seed_rate_per_acre"]["qty"] * area_acres, 2)
    seed_cost = round(seed_qty * crop_profile["seed_benchmark_price"]["price"], 2)
    npk = crop_profile["npk_per_acre_kg"]
    fert_cost = round(
        area_acres * (
            npk["urea"] * BENCHMARK_UNIT_PRICES["urea_per_kg"]
            + npk["dap"] * BENCHMARK_UNIT_PRICES["dap_per_kg"]
            + npk["mop"] * BENCHMARK_UNIT_PRICES["mop_per_kg"]
        ),
        2,
    )
    org = crop_profile["organic_per_acre"]
    organic_cost = round(
        area_acres * (
            org["fym_tonnes"] * BENCHMARK_UNIT_PRICES["fym_per_tonne"]
            + org["vermicompost_kg"] * BENCHMARK_UNIT_PRICES["vermicompost_per_kg"]
        ),
        2,
    )
    labour_cost = round(area_acres * crop_profile["labour_days_per_acre"] * BENCHMARK_UNIT_PRICES["labour_per_day"], 2)
    machinery_cost = round(area_acres * crop_profile["machinery_hours_per_acre"] * BENCHMARK_UNIT_PRICES["machinery_per_hour"], 2)
    protection_cost = round(area_acres * crop_profile["protection_per_acre"]["benchmark_cost"], 2)
    irrigation_cost = round(area_acres * crop_profile["irrigation_cycles"] * BENCHMARK_UNIT_PRICES["irrigation_per_cycle"], 2)

    total_est_expense = round(
        seed_cost + fert_cost + organic_cost + labour_cost + machinery_cost + protection_cost + irrigation_cost,
        2,
    )

    estimated_expenses = {
        "is_estimate": True,
        "currency": "INR",
        "total_estimated_cost": total_est_expense,
        "estimated_cost_per_acre": round(total_est_expense / area_acres, 2),
        "breakdown": [
            {"category": "Seeds / Seedlings", "estimated_inr": seed_cost},
            {"category": "Chemical Fertilizers (Urea/DAP/MOP)", "estimated_inr": fert_cost},
            {"category": "Organic Manure (FYM + Vermicompost)", "estimated_inr": organic_cost},
            {"category": "Labour Operations", "estimated_inr": labour_cost},
            {"category": "Machinery / Tillage", "estimated_inr": machinery_cost},
            {"category": "Crop Protection (IPM/Bio)", "estimated_inr": protection_cost},
            {"category": "Irrigation Operations", "estimated_inr": irrigation_cost},
        ],
        "note": "Indicative planning estimate based on UASB input norms and benchmark RSK/PACS prices. Actual costs vary by local labour and dealer rates.",
    }

    # Alternative Cultivation Scenarios (never relying on unsupported predictions)
    alternative_scenarios = [
        {
            "scenario_name": f"Scenario A (Primary): {canonical_crop} ({variety}) on {area_acres:.2f} acre(s)",
            "description": f"Standard {season} cultivation following UASB package of practices with {irrigation_method} irrigation.",
            "suitability": "Recommended when water and labour match crop schedule.",
            "indicative_cost_inr": total_est_expense,
        },
        {
            "scenario_name": f"Scenario B (Risk-Balanced Split): {round(area_acres * 0.6, 2)} ac {canonical_crop} + {round(area_acres * 0.4, 2)} ac Ragi / Pulse Intercrop",
            "description": "Splits acreage between primary crop and a drought-hardy millet/legume to buffer rainfall variability and market price swings.",
            "suitability": "Best for smallholders wanting lower weather & price concentration risk.",
            "indicative_cost_inr": round(total_est_expense * 0.78, 2),
        },
        {
            "scenario_name": f"Scenario C (Low-Input Organic / Integrated): Reduced Chemical + Jeevamrutha & Mulching",
            "description": "Replaces 30–40% chemical NPK with FYM, Vermicompost, and Jeevamrutha while conserving soil moisture.",
            "suitability": "Suitable if organic compost/livestock manure is already available on-farm.",
            "indicative_cost_inr": round(total_est_expense * 0.88, 2),
        },
    ]

    assumptions.extend([
        f"Cultivation area planned: {area_acres:.2f} acres (out of {total_land or 'unspecified'} total farm acres).",
        "Yields and prices are NOT predicted or guaranteed; planning focuses on verified agronomic schedules and cost transparency.",
        "Soil test adjustments apply only where verified Soil Health Card records exist.",
    ])

    limitations = [
        "Local micro-climate events (unseasonal hail, sudden pest outbreaks) require real-time field inspection.",
        "This assistant supports planning decisions and does NOT replace UAS Bangalore / KVK agricultural scientists.",
    ]
    if sowing_missing:
        limitations.append("Sowing date was tentative; update the sowing date to shift all calendar tasks accurately.")

    suitability = crop_intel.get("target_suitability") or {}
    match_text = f" ({suitability['match_percentage']}% agronomic match)" if suitability.get("match_percentage") else ""

    summary_text = (
        f"Prepared a {season} cultivation plan for {canonical_crop} ({variety}) across {area_acres:.2f} acre(s) "
        f"in {ctx.get('location', {}).get('district') or 'Karnataka'}{match_text}. "
        f"Generated {len(proposed_activities)} dated activities (requiring your approval), "
        f"assessed {len(weather_intel.get('risks', []))} weather factor(s), and estimated indicative cultivation expenses "
        f"at ₹{total_est_expense:,.0f} (₹{total_est_expense / area_acres:,.0f}/acre)."
    )

    farm_plan = {
        "crop_name": canonical_crop,
        "display_name": crop_profile["display_name"],
        "variety": variety,
        "area_acres": area_acres,
        "season": season,
        "sowing_date": sowing_date.strftime("%Y-%m-%d"),
        "irrigation_method": irrigation_method,
        "duration_days": crop_profile["duration_days"],
        "crop_planning_summary": summary_text,
        "proposed_activities": proposed_activities,
        "estimated_input_requirements": {
            "seeds": f"{seed_qty} {crop_profile['seed_rate_per_acre']['unit']}",
            "urea_kg": round(npk["urea"] * area_acres, 1),
            "dap_kg": round(npk["dap"] * area_acres, 1),
            "mop_kg": round(npk["mop"] * area_acres, 1),
            "fym_tonnes": round(org["fym_tonnes"] * area_acres, 1),
            "labour_person_days": round(crop_profile["labour_days_per_acre"] * area_acres, 1),
            "machinery_hours": round(crop_profile["machinery_hours_per_acre"] * area_acres, 1),
        },
        "important_dates": important_dates,
        "weather_risks": weather_intel.get("risks", []),
        "estimated_cultivation_expenses": estimated_expenses,
        "alternative_scenarios": alternative_scenarios,
        "missing_information": missing,
        "assumptions_and_limitations": {
            "assumptions": assumptions,
            "limitations": limitations,
        },
    }

    executed = list(state.get("agents_executed", [])) + ["FarmPlanningAgent"]
    return {
        "farm_plan": farm_plan,
        "suggested_tasks": suggested_tasks,
        "missing_information": missing,
        "assumptions": assumptions,
        "agents_executed": executed,
        "final_summary": summary_text,
    }
