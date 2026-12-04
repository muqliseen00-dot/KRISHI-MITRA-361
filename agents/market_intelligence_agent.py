"""
KRISHI MITRA 360° - Market Intelligence Agent
Retrieves AGMARKNET / KSAMB market prices, validates timestamps & sources,
compares nearby and regional markets, computes transport & handling costs,
and explains indicative net realization without guaranteeing prices or profits.
"""

from datetime import datetime
from services.market_service import compare_selling_options


def market_intelligence_agent(state):
    """Evaluates selling options and indicative net realization across mandis."""
    params = state.get("params", {})
    ctx = state.get("farm_context", {})
    loc = ctx.get("location", {})

    crop_name = params.get("crop_name")
    if not crop_name:
        # Try inferring from active maturity/harvestable crops in Farm Memory
        active = ctx.get("crops", {}).get("active_crops", [])
        mature = [c for c in active if (c.get("growth_stage") or "").lower() in ("maturity", "harvested", "fruiting")]
        if mature:
            crop_name = mature[0]["crop_name"]
        elif active:
            crop_name = active[0]["crop_name"]

    quantity_qtl = params.get("quantity_qtl")
    farmer_district = params.get("district") or loc.get("district") or "Mandya"
    transport_rate_km = params.get("transport_rate_per_km")
    transport_cost_qtl = params.get("transport_cost_per_qtl")
    handling_qtl = params.get("handling_cost_per_qtl", 45.0)
    mandi_fee_pct = params.get("mandi_fee_pct", 1.0)
    custom_distances = params.get("custom_distances")

    comparison = compare_selling_options(
        crop_name=crop_name,
        quantity_qtl=quantity_qtl,
        farmer_district=farmer_district,
        transport_rate_per_km_trip=transport_rate_km,
        transport_cost_per_qtl=transport_cost_qtl,
        handling_cost_per_qtl=handling_qtl,
        mandi_fee_pct=mandi_fee_pct,
        custom_distances=custom_distances,
    )

    executed = list(state.get("agents_executed", [])) + ["MarketIntelligenceAgent"]
    missing = list(state.get("missing_information", []))
    assumptions = list(state.get("assumptions", []))
    sources = list(state.get("data_sources", []))

    if comparison["status"] != "ready":
        for m in comparison.get("missing_inputs", []):
            if m not in missing:
                missing.append(m)
        summary = (
            f"Identified crop '{crop_name or 'Unspecified'}' in {farmer_district}. "
            f"Before comparing mandi net realization, please provide: {', '.join(comparison.get('missing_inputs', []))}."
        )
        return {
            "market_intelligence": comparison,
            "missing_information": missing,
            "agents_executed": executed,
            "final_summary": summary,
        }

    for a in comparison.get("assumptions", []):
        if a not in assumptions:
            assumptions.append(a)

    for opt in comparison["options"]:
        sources.append({
            "source": f"{opt['source']} ({opt['mandi']})",
            "timestamp": opt["price_timestamp"],
            "status": "Validated" if opt["source_validated"] else "Unverified",
        })

    best = comparison["highest_net_option"]
    nearest = comparison["nearest_option"]
    if best["mandi"] == nearest["mandi"]:
        summary = (
            f"Compared {len(comparison['options'])} Karnataka mandis for {comparison['quantity_qtl']:.1f} Qtl of {crop_name}. "
            f"{best['mandi']} (nearest at {best['distance_km'] or 'local'} km) currently shows the highest indicative net "
            f"realization of ₹{best['indicative_net_realization']:,.0f} (modal ₹{best['modal_price']}/Qtl minus "
            f"₹{best['total_selling_cost']:,.0f} transport & handling), based on {best['price_timestamp']} data."
        )
    else:
        diff = best["indicative_net_realization"] - nearest["indicative_net_realization"]
        summary = (
            f"Compared {len(comparison['options'])} Karnataka mandis for {comparison['quantity_qtl']:.1f} Qtl of {crop_name} from {farmer_district}. "
            f"{best['mandi']} offers higher indicative net realization (₹{best['indicative_net_realization']:,.0f}, "
            f"modal ₹{best['modal_price']}/Qtl) compared to nearby {nearest['mandi']} (₹{nearest['indicative_net_realization']:,.0f}, "
            f"modal ₹{nearest['modal_price']}/Qtl) — an indicative difference of ₹{diff:,.0f} after ₹{best['transport_cost']:,.0f} transport "
            f"and ₹{best['handling_cost'] + best['mandi_fee']:,.0f} handling/fees. Review perishability & transit risk before choosing."
        )

    return {
        "market_intelligence": comparison,
        "missing_information": missing,
        "assumptions": assumptions,
        "data_sources": sources,
        "agents_executed": executed,
        "final_summary": summary,
    }
