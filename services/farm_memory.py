"""
KRISHI MITRA 360° - Farm Memory & Context Intelligence Service
Maintains persistent farm context, planning history, activity calendar, expenses,
market comparisons, selling decisions, harvest records, and farmer feedback.
Never fabricates missing historical or soil test data.
"""

import json
from datetime import datetime
from models import (
    db, User, FarmerProfile, Farm, SoilRecord, CropRecommendation,
    DiseaseScan, FarmingTask, Expense, FarmCropRecord, CropPlan,
    InputPlan, MarketComparisonRecord, SellingDecision, HarvestSaleRecord,
    FarmMemoryLog
)


def record_memory_event(user_id, event_type, summary, details=None):
    """Persists an episodic Farm Memory event."""
    log = FarmMemoryLog(
        user_id=user_id,
        event_type=event_type,
        summary=summary[:255],
        details_json=json.dumps(details, default=str) if details is not None else None
    )
    db.session.add(log)
    db.session.commit()
    return log


def get_farm_context(user_id):
    """
    Aggregates the complete persistent Farm Context Intelligence for a user.
    Used as shared context across all specialized agents.
    Explicitly flags unavailable/missing data instead of inventing values.
    """
    user = db.session.get(User, user_id)
    if not user:
        return None

    profile = FarmerProfile.query.filter_by(user_id=user_id).first()
    farms = Farm.query.filter_by(user_id=user_id).all()
    primary_farm = farms[0] if farms else None

    crop_records = FarmCropRecord.query.filter_by(user_id=user_id).order_by(FarmCropRecord.created_at.desc()).all()
    active_crops = [c for c in crop_records if c.status == 'Active']
    planned_crops = [c for c in crop_records if c.status == 'Planned']
    previous_crops = [c for c in crop_records if c.status == 'Previous']

    latest_soil = SoilRecord.query.filter_by(user_id=user_id).order_by(SoilRecord.test_date.desc()).first()
    expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()
    tasks = FarmingTask.query.filter_by(user_id=user_id).order_by(FarmingTask.due_date.asc()).all()
    recent_scans = DiseaseScan.query.filter_by(user_id=user_id).order_by(DiseaseScan.created_at.desc()).limit(5).all()
    harvest_sales = HarvestSaleRecord.query.filter_by(user_id=user_id).order_by(HarvestSaleRecord.created_at.desc()).all()
    selling_decisions = SellingDecision.query.filter_by(user_id=user_id).order_by(SellingDecision.created_at.desc()).all()
    crop_plans = CropPlan.query.filter_by(user_id=user_id).order_by(CropPlan.created_at.desc()).all()
    input_plans = InputPlan.query.filter_by(user_id=user_id).order_by(InputPlan.created_at.desc()).all()
    market_comparisons = MarketComparisonRecord.query.filter_by(user_id=user_id).order_by(MarketComparisonRecord.created_at.desc()).all()

    total_land = profile.landholding_acres if profile else (primary_farm.land_size_acres if primary_farm else None)
    available_land = (
        profile.available_cultivated_acres
        if profile and profile.available_cultivated_acres is not None
        else total_land
    )

    actual_expenses = [e for e in expenses if e.transaction_type == 'Expense' and not e.is_estimate]
    estimated_expenses = [e for e in expenses if e.transaction_type == 'Expense' and e.is_estimate]
    actual_income = [e for e in expenses if e.transaction_type == 'Income' and not e.is_estimate]

    total_actual_expense = sum(e.amount for e in actual_expenses)
    total_estimated_expense = sum(e.amount for e in estimated_expenses)
    total_actual_income = sum(e.amount for e in actual_income)

    # Identify genuinely missing context fields rather than fabricating them
    missing_context = []
    if not profile or not profile.district:
        missing_context.append("Farm district/location is not set in My Farm Profile.")
    if total_land is None or total_land <= 0:
        missing_context.append("Total farm land area (acres) is missing.")
    if not latest_soil:
        missing_context.append("Soil test results (pH, N, P, K, Organic Carbon) are unavailable. Please enter Soil Health Card data or schedule a soil test.")
    if not active_crops:
        missing_context.append("No active crop plot records (crop type, variety, sowing date, growth stage) are recorded yet.")
    if not profile or not profile.irrigation_source:
        missing_context.append("Irrigation facility details are not recorded.")

    soil_info = None
    if latest_soil:
        soil_info = {
            "available": True,
            "sample_name": latest_soil.sample_name,
            "soil_type": latest_soil.soil_type,
            "ph_level": latest_soil.ph_level,
            "nitrogen": latest_soil.nitrogen,
            "phosphorus": latest_soil.phosphorus,
            "potassium": latest_soil.potassium,
            "organic_carbon": latest_soil.organic_carbon,
            "test_date": latest_soil.test_date.strftime("%Y-%m-%d") if latest_soil.test_date else None,
            "recommended_amendments": latest_soil.recommended_amendments,
        }
    else:
        soil_info = {
            "available": False,
            "soil_type": primary_farm.soil_type if primary_farm else None,
            "note": "Soil test results unavailable; soil testing recommended before finalizing chemical fertilizer dosages."
        }

    return {
        "user_id": user.id,
        "farmer_name": user.full_name,
        "preferred_language": user.preferred_language,
        "location": {
            "district": profile.district if profile else None,
            "taluk": profile.taluk if profile else None,
            "village": profile.village if profile else None,
            "latitude": primary_farm.latitude if primary_farm else None,
            "longitude": primary_farm.longitude if primary_farm else None,
        },
        "land": {
            "total_land_acres": total_land,
            "available_cultivated_acres": available_land,
            "survey_number": primary_farm.survey_number if primary_farm else None,
            "farm_name": primary_farm.farm_name if primary_farm else None,
        },
        "crops": {
            "primary_crops_text": profile.primary_crops if profile else "",
            "active_crops": [
                {
                    "id": c.id,
                    "crop_name": c.crop_name,
                    "variety": c.variety,
                    "area_acres": c.area_acres,
                    "sowing_date": c.sowing_date.strftime("%Y-%m-%d") if c.sowing_date else None,
                    "growth_stage": c.growth_stage,
                    "season": c.season,
                    "irrigation_method": c.irrigation_method,
                    "expected_harvest_date": c.expected_harvest_date.strftime("%Y-%m-%d") if c.expected_harvest_date else None,
                    "notes": c.notes,
                }
                for c in active_crops
            ],
            "planned_crops": [
                {
                    "id": c.id,
                    "crop_name": c.crop_name,
                    "variety": c.variety,
                    "area_acres": c.area_acres,
                    "season": c.season,
                    "growth_stage": c.growth_stage,
                }
                for c in planned_crops
            ],
            "previous_crops": [
                {
                    "id": c.id,
                    "crop_name": c.crop_name,
                    "variety": c.variety,
                    "area_acres": c.area_acres,
                    "season": c.season,
                    "actual_yield_quintals": c.actual_yield_quintals,
                    "notes": c.notes,
                }
                for c in previous_crops
            ],
        },
        "soil": soil_info,
        "irrigation": {
            "facilities": profile.irrigation_source if profile else (primary_farm.water_source if primary_farm else None),
        },
        "resources": profile.available_resources if profile else None,
        "preferences": {
            "farming_type": profile.farming_type if profile else None,
            "farmer_preferences": profile.farmer_preferences if profile else None,
            "kisan_credit_card": profile.kisan_credit_card if profile else False,
            "soil_health_card": profile.soil_health_card if profile else False,
        },
        "financial_history": {
            "total_actual_expense": round(total_actual_expense, 2),
            "total_estimated_expense": round(total_estimated_expense, 2),
            "total_actual_income": round(total_actual_income, 2),
            "actual_expense_count": len(actual_expenses),
            "recent_expenses": [
                {
                    "id": e.id,
                    "type": e.transaction_type,
                    "category": e.category,
                    "amount": e.amount,
                    "date": e.date.strftime("%Y-%m-%d") if e.date else None,
                    "crop_or_activity": e.crop_or_activity,
                    "is_estimate": e.is_estimate,
                }
                for e in expenses[:10]
            ],
        },
        "tasks_summary": {
            "total": len(tasks),
            "suggested": sum(1 for t in tasks if t.status == 'Suggested'),
            "approved": sum(1 for t in tasks if t.status == 'Approved' and not t.is_completed),
            "postponed": sum(1 for t in tasks if t.status == 'Postponed'),
            "completed": sum(1 for t in tasks if t.is_completed or t.status == 'Completed'),
        },
        "recent_disease_alerts": [
            {
                "crop": s.crop_name,
                "disease": s.detected_disease,
                "severity": s.severity,
                "date": s.created_at.strftime("%Y-%m-%d"),
            }
            for s in recent_scans
        ],
        "history_counts": {
            "crop_plans": len(crop_plans),
            "input_plans": len(input_plans),
            "market_comparisons": len(market_comparisons),
            "selling_decisions": len(selling_decisions),
            "harvest_sales": len(harvest_sales),
        },
        "recent_harvest_sales": [
            {
                "id": hs.id,
                "crop_name": hs.crop_name,
                "harvested_quantity_qtl": hs.harvested_quantity_qtl,
                "sold_quantity_qtl": hs.sold_quantity_qtl,
                "actual_mandi": hs.actual_mandi,
                "actual_price_per_qtl": hs.actual_price_per_qtl,
                "actual_net_realization": hs.actual_net_realization,
                "harvest_date": hs.harvest_date.strftime("%Y-%m-%d") if hs.harvest_date else None,
            }
            for hs in harvest_sales[:5]
        ],
        "missing_context": missing_context,
        "retrieved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def get_planning_history(user_id):
    """Returns comprehensive Farm Memory history across all modules."""
    return {
        "crop_plans": CropPlan.query.filter_by(user_id=user_id).order_by(CropPlan.created_at.desc()).all(),
        "input_plans": InputPlan.query.filter_by(user_id=user_id).order_by(InputPlan.created_at.desc()).all(),
        "market_comparisons": MarketComparisonRecord.query.filter_by(user_id=user_id).order_by(MarketComparisonRecord.created_at.desc()).all(),
        "selling_decisions": SellingDecision.query.filter_by(user_id=user_id).order_by(SellingDecision.created_at.desc()).all(),
        "harvest_sales": HarvestSaleRecord.query.filter_by(user_id=user_id).order_by(HarvestSaleRecord.created_at.desc()).all(),
        "completed_tasks": FarmingTask.query.filter_by(user_id=user_id, is_completed=True).order_by(FarmingTask.due_date.desc()).all(),
        "memory_logs": FarmMemoryLog.query.filter_by(user_id=user_id).order_by(FarmMemoryLog.created_at.desc()).limit(30).all(),
    }
