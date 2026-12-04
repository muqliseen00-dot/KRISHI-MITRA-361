"""
KRISHI MITRA 360° - Domain Intelligence Agents
1. FarmMemoryAgent: Loads persistent Farm Context Intelligence.
2. CropIntelligenceAgent: Evaluates agronomic suitability & crop requirements.
3. WeatherIntelligenceAgent: Retrieves live/benchmark weather & farm risks.
4. SoilIntelligenceAgent: Evaluates recorded soil test data (never fabricates missing tests).
"""

from datetime import datetime
from services.farm_memory import get_farm_context
from services.weather_service import get_weather_data
from ai_models.crop_advisor import recommend_crops
from agents.knowledge_base import get_crop_profile


def _append_unique(existing, new_items):
    merged = list(existing or [])
    for item in new_items:
        if item not in merged:
            merged.append(item)
    return merged


def farm_memory_agent(state):
    """Loads persistent farm profile, crops, soil, expenses, and history."""
    user_id = state.get("user_id")
    ctx = get_farm_context(user_id) if user_id else {}
    executed = list(state.get("agents_executed", [])) + ["FarmMemoryAgent"]
    missing = _append_unique(state.get("missing_information"), (ctx or {}).get("missing_context", []))
    sources = list(state.get("data_sources", [])) + [{
        "source": "Krishi Mitra Farm Memory (SQLite)",
        "timestamp": (ctx or {}).get("retrieved_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        "status": "Verified Local Record",
    }]
    return {
        "farm_context": ctx or {},
        "agents_executed": executed,
        "missing_information": missing,
        "data_sources": sources,
    }


def crop_intelligence_agent(state):
    """Evaluates target crop or ranks suitable crops using UASB/ICAR agronomic rules."""
    params = state.get("params", {})
    ctx = state.get("farm_context", {})
    soil_ctx = ctx.get("soil", {})
    land_ctx = ctx.get("land", {})
    loc_ctx = ctx.get("location", {})

    crop_name = params.get("crop_name")
    if not crop_name and ctx.get("crops", {}).get("active_crops"):
        crop_name = ctx["crops"]["active_crops"][0]["crop_name"]

    area_acres = params.get("area_acres") or land_ctx.get("available_cultivated_acres") or land_ctx.get("total_land_acres") or 1.0
    season = params.get("season") or "Kharif"
    soil_type = params.get("soil_type") or soil_ctx.get("soil_type") or "Red Loamy"
    soil_ph = params.get("soil_ph") or soil_ctx.get("ph_level") or 6.5
    water_avail = params.get("water_availability") or "Moderate"
    district = params.get("district") or loc_ctx.get("district") or "Mandya"

    ranked = recommend_crops(
        location=district,
        soil_type=soil_type,
        soil_ph=soil_ph,
        n_val=soil_ctx.get("nitrogen"),
        p_val=soil_ctx.get("phosphorus"),
        k_val=soil_ctx.get("potassium"),
        land_size=area_acres,
        season=season,
        water_source=water_avail,
    )

    canonical_crop, profile_data = get_crop_profile(crop_name)
    selected_match = None
    if canonical_crop:
        for r in ranked:
            if canonical_crop.lower() in r["name"].lower():
                selected_match = r
                break

    executed = list(state.get("agents_executed", [])) + ["CropIntelligenceAgent"]
    sources = list(state.get("data_sources", [])) + [{
        "source": "UAS Bangalore / ICAR Crop Knowledge Base",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
        "status": "Agronomic Reference",
    }]

    return {
        "crop_intelligence": {
            "target_crop": canonical_crop or crop_name,
            "crop_profile": profile_data,
            "target_suitability": selected_match,
            "top_recommendations": ranked[:3],
            "evaluated_season": season,
            "evaluated_district": district,
        },
        "agents_executed": executed,
        "data_sources": sources,
    }


def weather_intelligence_agent(state):
    """Fetches meteorological forecast & translates into crop-operation risks."""
    params = state.get("params", {})
    ctx = state.get("farm_context", {})
    district = params.get("district") or ctx.get("location", {}).get("district") or "Mandya"

    weather = get_weather_data(district)
    risks = []
    if weather.get("rain_prob", 0) >= 60 or weather.get("precipitation", 0) >= 5.0:
        risks.append({
            "severity": "High",
            "risk": "Heavy/Moderate Rain Forecast",
            "impact": f"Rain probability is {weather['rain_prob']}% in {district}. Avoid foliar spraying and delay irrigation; protect harvested produce.",
        })
    elif weather.get("rain_prob", 0) >= 35:
        risks.append({
            "severity": "Moderate",
            "risk": "Intermittent Shower Possibility",
            "impact": f"Rain probability {weather['rain_prob']}% — schedule sprays early morning (7–10 AM) and check field drainage.",
        })
    if weather.get("wind_speed", 0) > 18:
        risks.append({
            "severity": "High",
            "risk": "High Wind Drift Risk",
            "impact": f"Wind speed {weather['wind_speed']} km/h causes spray drift. Postpone pesticide/micronutrient spraying.",
        })
    if weather.get("temperature", 28) > 33 and weather.get("humidity", 60) < 45:
        risks.append({
            "severity": "Moderate",
            "risk": "Heat & Evapotranspiration Stress",
            "impact": "High daytime temperature with low humidity increases moisture loss; prefer evening drip cycles.",
        })
    if not risks:
        risks.append({
            "severity": "Low",
            "risk": "Favorable Field Weather Window",
            "impact": f"Current conditions in {district} ({weather['temperature']}°C, {weather['condition']}) support normal field operations.",
        })

    executed = list(state.get("agents_executed", [])) + ["WeatherIntelligenceAgent"]
    sources = list(state.get("data_sources", [])) + [{
        "source": weather.get("source_badge", "Weather Service"),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
        "status": "Live API" if weather.get("is_live_api") else "Verified KSNDMC Benchmark",
    }]

    return {
        "weather_intelligence": {
            "weather": weather,
            "risks": risks,
        },
        "agents_executed": executed,
        "data_sources": sources,
    }


def soil_intelligence_agent(state):
    """Evaluates recorded soil test data without inventing missing test numbers."""
    ctx = state.get("farm_context", {})
    soil_ctx = ctx.get("soil", {})
    params = state.get("params", {})

    executed = list(state.get("agents_executed", [])) + ["SoilIntelligenceAgent"]
    missing = list(state.get("missing_information", []))

    if soil_ctx.get("available"):
        ph = soil_ctx["ph_level"]
        n = soil_ctx["nitrogen"]
        p = soil_ctx["phosphorus"]
        k = soil_ctx["potassium"]
        notes = []
        if ph < 5.8:
            notes.append(f"Acidic soil (pH {ph}) — consider agricultural lime/dolomite based on KVK buffer test.")
        elif ph > 7.8:
            notes.append(f"Alkaline soil (pH {ph}) — consider gypsum & organic compost conditioning.")
        else:
            notes.append(f"Optimal soil pH ({ph}) for most Karnataka dryland & vegetable crops.")
        if n < 50:
            notes.append("Low Nitrogen recorded; split nitrogen doses and green manuring recommended.")
        if p < 25:
            notes.append("Low Phosphorus recorded; incorporate rock phosphate/DAP with organic matter.")
        if k < 30:
            notes.append("Low Potassium recorded; ensure adequate MOP/wood-ash potassium.")

        soil_intel = {
            "soil_test_available": True,
            "soil_type": soil_ctx.get("soil_type"),
            "ph_level": ph,
            "npk": {"N": n, "P": p, "K": k},
            "organic_carbon": soil_ctx.get("organic_carbon"),
            "test_date": soil_ctx.get("test_date"),
            "interpretation": notes,
        }
    else:
        msg = "Soil test results (pH, N, P, K) are NOT on file. Standard UASB baseline assumptions are used only for indicative preview; please complete a soil test at your nearest RSK/KVK."
        missing = _append_unique(missing, [msg])
        soil_intel = {
            "soil_test_available": False,
            "soil_type": params.get("soil_type") or soil_ctx.get("soil_type") or "Not Specified",
            "interpretation": [msg],
        }

    return {
        "soil_intelligence": soil_intel,
        "missing_information": missing,
        "agents_executed": executed,
    }
