"""
KRISHI MITRA 360° - Financial Record Agent
Computes:
- Total cultivation cost = Sum of recorded cultivation expenses
- Cost per acre = Total cultivation cost / Cultivated area
- Indicative net realization = Expected selling revenue - Selling and transportation expenses
- Indicative profit or loss = Revenue - Total recorded cultivation and selling expenses
Clearly distinguishes Actual Recorded figures from Indicative Estimates.
"""

from datetime import datetime
from models import Expense


def compute_financial_summary(user_id, cultivated_acres=None, crop_filter=None, expected_revenue=None, selling_and_transport_cost=0.0):
    """Pure calculation helper reusable by FinancialRecordAgent and /expense-tracker."""
    expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()
    if crop_filter:
        cf = crop_filter.strip().lower()
        filtered = [e for e in expenses if cf in (e.crop_or_activity or "").lower()]
    else:
        filtered = expenses

    selling_cats = {"Transportation", "Harvesting", "Packaging"}
    actual_cultivation_items = [
        e for e in filtered
        if e.transaction_type == "Expense" and not e.is_estimate and e.category not in selling_cats
    ]
    actual_selling_items = [
        e for e in filtered
        if e.transaction_type == "Expense" and not e.is_estimate and e.category in selling_cats
    ]
    estimated_expense_items = [
        e for e in filtered
        if e.transaction_type == "Expense" and e.is_estimate
    ]
    actual_income_items = [
        e for e in filtered
        if e.transaction_type == "Income" and not e.is_estimate
    ]

    total_actual_cultivation = round(sum(e.amount for e in actual_cultivation_items), 2)
    total_actual_selling = round(sum(e.amount for e in actual_selling_items), 2)
    total_actual_all_expenses = round(total_actual_cultivation + total_actual_selling, 2)
    total_estimated_expenses = round(sum(e.amount for e in estimated_expense_items), 2)
    total_actual_income = round(sum(e.amount for e in actual_income_items), 2)

    cost_per_acre = (
        round(total_actual_all_expenses / cultivated_acres, 2)
        if cultivated_acres and cultivated_acres > 0
        else None
    )

    indicative_net_realization = None
    indicative_profit_loss = None
    if expected_revenue is not None:
        indicative_net_realization = round(float(expected_revenue) - float(selling_and_transport_cost), 2)
        total_combined_expenses = total_actual_cultivation + float(selling_and_transport_cost)
        indicative_profit_loss = round(float(expected_revenue) - total_combined_expenses, 2)

    recorded_net_pl = round(total_actual_income - total_actual_all_expenses, 2)

    # Category breakdown (actual recorded expenses)
    category_breakdown = {}
    for e in actual_cultivation_items + actual_selling_items:
        category_breakdown[e.category] = round(category_breakdown.get(e.category, 0.0) + e.amount, 2)

    return {
        "crop_filter": crop_filter,
        "cultivated_acres": cultivated_acres,
        "actual_recorded": {
            "total_cultivation_cost": total_actual_cultivation,
            "total_selling_cost": total_actual_selling,
            "total_recorded_expenses": total_actual_all_expenses,
            "total_recorded_income": total_actual_income,
            "recorded_net_profit_loss": recorded_net_pl,
            "cost_per_acre": cost_per_acre,
            "category_breakdown": category_breakdown,
        },
        "estimates_and_projections": {
            "recorded_estimated_expenses": total_estimated_expenses,
            "expected_selling_revenue": expected_revenue,
            "selling_and_transportation_expenses": round(float(selling_and_transport_cost), 2),
            "indicative_net_realization": indicative_net_realization,
            "indicative_profit_or_loss": indicative_profit_loss,
            "is_estimate": True,
        },
        "computed_at": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
        "disclaimer": "Actual recorded transactions are separated from indicative estimates. Revenue and profitability are never guaranteed.",
    }


def financial_record_agent(state):
    """LangGraph node summarizing farm financial records, cost per acre, and indicative P&L."""
    user_id = state.get("user_id")
    ctx = state.get("farm_context", {})
    params = state.get("params", {})
    market_intel = state.get("market_intelligence", {})
    farm_plan = state.get("farm_plan", {})
    input_plan = state.get("input_plan", {})

    area = params.get("area_acres") or ctx.get("land", {}).get("available_cultivated_acres") or ctx.get("land", {}).get("total_land_acres")
    crop_name = params.get("crop_name") or market_intel.get("crop") or farm_plan.get("crop_name") or input_plan.get("crop_name")

    expected_rev = None
    sell_cost = 0.0
    if market_intel.get("status") == "ready" and market_intel.get("highest_net_option"):
        top = market_intel["highest_net_option"]
        expected_rev = top["gross_revenue_modal"]
        sell_cost = top["total_selling_cost"]

    summary = compute_financial_summary(
        user_id=user_id,
        cultivated_acres=float(area) if area else None,
        crop_filter=crop_name if params.get("filter_by_crop") else None,
        expected_revenue=expected_rev,
        selling_and_transport_cost=sell_cost,
    )

    if input_plan.get("status") == "ready":
        summary["estimates_and_projections"]["planned_input_cost"] = input_plan["total_estimated_cost"]
        summary["estimates_and_projections"]["planned_cost_per_acre"] = input_plan["estimated_cost_per_acre"]
    elif farm_plan.get("estimated_cultivation_expenses"):
        summary["estimates_and_projections"]["planned_input_cost"] = farm_plan["estimated_cultivation_expenses"]["total_estimated_cost"]
        summary["estimates_and_projections"]["planned_cost_per_acre"] = farm_plan["estimated_cultivation_expenses"]["estimated_cost_per_acre"]

    executed = list(state.get("agents_executed", [])) + ["FinancialRecordAgent"]
    return {
        "financial_analysis": summary,
        "agents_executed": executed,
    }
