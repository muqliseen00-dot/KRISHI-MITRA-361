"""
KRISHI MITRA 360° - Multi-Agent StateGraph Orchestrator
Routes farmer requests selectively based on intent without executing unnecessary agents:
- crop_planning:       FarmMemory -> CropIntelligence -> WeatherIntelligence -> SoilIntelligence -> FarmPlanning
- input_estimation:    FarmMemory -> CropIntelligence -> SoilIntelligence -> InputPlanning -> FinancialRecord
- selling_decision:    FarmMemory -> MarketIntelligence -> FinancialRecord
- full_seasonal_plan:  FarmMemory -> CropIntelligence -> WeatherIntelligence -> SoilIntelligence -> FarmPlanning -> InputPlanning -> FinancialRecord
- task_generation:     FarmMemory -> CropIntelligence -> WeatherIntelligence -> FarmPlanning
"""

from agents.workflow_graph import StateGraph, START, END, FarmWorkflowState, LANGGRAPH_BACKEND
from agents.domain_agents import (
    farm_memory_agent,
    crop_intelligence_agent,
    weather_intelligence_agent,
    soil_intelligence_agent,
)
from agents.farm_planning_agent import farm_planning_agent
from agents.input_planning_agent import input_planning_agent
from agents.market_intelligence_agent import market_intelligence_agent
from agents.financial_record_agent import financial_record_agent

ALL_AGENT_NAMES = [
    "FarmMemoryAgent",
    "CropIntelligenceAgent",
    "WeatherIntelligenceAgent",
    "SoilIntelligenceAgent",
    "FarmPlanningAgent",
    "InputPlanningAgent",
    "MarketIntelligenceAgent",
    "FinancialRecordAgent",
]

INTENT_PIPELINES = {
    "crop_planning": [
        "FarmMemoryAgent",
        "CropIntelligenceAgent",
        "WeatherIntelligenceAgent",
        "SoilIntelligenceAgent",
        "FarmPlanningAgent",
    ],
    "input_estimation": [
        "FarmMemoryAgent",
        "CropIntelligenceAgent",
        "SoilIntelligenceAgent",
        "InputPlanningAgent",
        "FinancialRecordAgent",
    ],
    "selling_decision": [
        "FarmMemoryAgent",
        "MarketIntelligenceAgent",
        "FinancialRecordAgent",
    ],
    "full_seasonal_plan": [
        "FarmMemoryAgent",
        "CropIntelligenceAgent",
        "WeatherIntelligenceAgent",
        "SoilIntelligenceAgent",
        "FarmPlanningAgent",
        "InputPlanningAgent",
        "FinancialRecordAgent",
    ],
    "task_generation": [
        "FarmMemoryAgent",
        "CropIntelligenceAgent",
        "WeatherIntelligenceAgent",
        "FarmPlanningAgent",
    ],
}


def classify_intent(query_text="", explicit_intent=None):
    """Determines workflow intent from explicit selection or farmer query."""
    if explicit_intent in INTENT_PIPELINES:
        return explicit_intent

    q = (query_text or "").lower()
    if any(k in q for k in ["sell", "market", "mandi", "return", "price", "apmc", "harvested", "ಮಾರಾಟ", "ಮಾರುಕಟ್ಟೆ", "ಬೆಲೆ"]):
        return "selling_decision"
    if any(k in q for k in ["full season", "seasonal plan", "complete plan", "end-to-end", "budget and plan", "ಸಂಪೂರ್ಣ ಯೋಜನೆ"]):
        return "full_seasonal_plan"
    if any(k in q for k in ["input", "seed", "fertilizer", "urea", "dap", "labour", "machinery", "cost calculate", "ಗೊಬ್ಬರ", "ಬೀಜ"]):
        return "input_estimation"
    if any(k in q for k in ["task", "activity", "calendar", "schedule", "when to", "ಕಾರ್ಯ", "ಕ್ಯಾಲೆಂಡರ್"]):
        return "task_generation"
    return "crop_planning"


def _build_orchestrator_graph():
    """Constructs the StateGraph with conditional intent routing."""
    graph = StateGraph(FarmWorkflowState)

    graph.add_node("FarmMemoryAgent", farm_memory_agent)
    graph.add_node("CropIntelligenceAgent", crop_intelligence_agent)
    graph.add_node("WeatherIntelligenceAgent", weather_intelligence_agent)
    graph.add_node("SoilIntelligenceAgent", soil_intelligence_agent)
    graph.add_node("FarmPlanningAgent", farm_planning_agent)
    graph.add_node("InputPlanningAgent", input_planning_agent)
    graph.add_node("MarketIntelligenceAgent", market_intelligence_agent)
    graph.add_node("FinancialRecordAgent", financial_record_agent)

    graph.add_edge(START, "FarmMemoryAgent")

    # After FarmMemory: selling_decision skips Crop/Weather/Soil and goes straight to MarketIntelligence
    graph.add_conditional_edges(
        "FarmMemoryAgent",
        lambda s: "selling_decision" if s.get("intent") == "selling_decision" else "agronomic",
        {
            "selling_decision": "MarketIntelligenceAgent",
            "agronomic": "CropIntelligenceAgent",
        },
    )

    # After CropIntelligence: input_estimation skips WeatherIntelligence and goes to SoilIntelligence
    graph.add_conditional_edges(
        "CropIntelligenceAgent",
        lambda s: "input_estimation" if s.get("intent") == "input_estimation" else "weather",
        {
            "input_estimation": "SoilIntelligenceAgent",
            "weather": "WeatherIntelligenceAgent",
        },
    )

    # After WeatherIntelligence: task_generation skips SoilIntelligence and goes to FarmPlanning
    graph.add_conditional_edges(
        "WeatherIntelligenceAgent",
        lambda s: "task_generation" if s.get("intent") == "task_generation" else "soil",
        {
            "task_generation": "FarmPlanningAgent",
            "soil": "SoilIntelligenceAgent",
        },
    )

    # After SoilIntelligence: input_estimation goes to InputPlanning; planning goes to FarmPlanning
    graph.add_conditional_edges(
        "SoilIntelligenceAgent",
        lambda s: "input_estimation" if s.get("intent") == "input_estimation" else "farm_planning",
        {
            "input_estimation": "InputPlanningAgent",
            "farm_planning": "FarmPlanningAgent",
        },
    )

    # After FarmPlanning: full_seasonal_plan chains into InputPlanning; crop_planning / task_generation end
    graph.add_conditional_edges(
        "FarmPlanningAgent",
        lambda s: "full_seasonal_plan" if s.get("intent") == "full_seasonal_plan" else "done",
        {
            "full_seasonal_plan": "InputPlanningAgent",
            "done": END,
        },
    )

    # InputPlanning -> FinancialRecord -> END
    graph.add_edge("InputPlanningAgent", "FinancialRecordAgent")
    # MarketIntelligence -> FinancialRecord -> END
    graph.add_edge("MarketIntelligenceAgent", "FinancialRecordAgent")
    graph.add_edge("FinancialRecordAgent", END)

    return graph.compile()


_COMPILED_WORKFLOW = _build_orchestrator_graph()


def _extract_params_from_query(query_text, params):
    """Lightweight helper to extract crop & area/quantity hints from natural language if not in params."""
    merged = dict(params or {})
    q = (query_text or "").lower()

    if not merged.get("crop_name"):
        for crop in ["tomato", "ragi", "paddy", "maize", "sugarcane", "onion", "cotton", "groundnut"]:
            if crop in q:
                merged["crop_name"] = crop.capitalize()
                break

    if not merged.get("season"):
        for season in ["kharif", "rabi", "summer"]:
            if season in q:
                merged["season"] = season.capitalize()
                break

    return merged


def run_farm_assistant_workflow(user_id, query_text="", explicit_intent=None, params=None):
    """
    Runs the multi-agent StateGraph workflow for a farmer request.
    Returns structured FarmWorkflowState with selective execution trace and safety disclaimers.
    """
    intent = classify_intent(query_text, explicit_intent=explicit_intent)
    resolved_params = _extract_params_from_query(query_text, params)

    initial_state: FarmWorkflowState = {
        "user_id": user_id,
        "intent": intent,
        "user_query": query_text,
        "params": resolved_params,
        "agents_executed": [],
        "missing_information": [],
        "assumptions": [],
        "data_sources": [],
        "safety_disclaimers": [
            "Decision-support guidance only — does not replace UAS Bangalore / KVK agricultural experts.",
            "Cost and net realization figures are indicative estimates unless labeled Actual Recorded.",
            "Future market prices, crop yields, and profits are NOT guaranteed.",
        ],
        "graph_backend": LANGGRAPH_BACKEND,
    }

    result = _COMPILED_WORKFLOW.invoke(initial_state)

    executed_set = set(result.get("agents_executed", []))
    skipped = [
        {
            "agent": name,
            "reason": f"Not required for '{intent}' intent (selective orchestration).",
        }
        for name in ALL_AGENT_NAMES
        if name not in executed_set
    ]
    result["agents_skipped"] = skipped
    return result
