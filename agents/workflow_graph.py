"""
KRISHI MITRA 360° - LangGraph-Compatible StateGraph & Shared Workflow State
Uses langgraph.graph.StateGraph when installed, or provides a deterministic
drop-in StateGraph implementation with TypedDict shared state and conditional routing.
"""

from typing import Any, Callable, Dict, List, Optional, TypedDict

START = "__start__"
END = "__end__"

try:
    from langgraph.graph import StateGraph as _LangGraphStateGraph, START as _LG_START, END as _LG_END  # type: ignore
    LANGGRAPH_BACKEND = "langgraph"
    StateGraph = _LangGraphStateGraph
    START = _LG_START
    END = _LG_END
except ImportError:
    LANGGRAPH_BACKEND = "builtin_state_graph"

    class _CompiledGraph:
        def __init__(self, nodes, edges, conditional_edges, entry_point):
            self.nodes = nodes
            self.edges = edges
            self.conditional_edges = conditional_edges
            self.entry_point = entry_point

        def invoke(self, initial_state: Dict[str, Any]) -> Dict[str, Any]:
            state = dict(initial_state)
            current = self.entry_point
            visited = 0
            max_steps = 25

            while current and current != END and visited < max_steps:
                visited += 1
                node_fn = self.nodes.get(current)
                if node_fn:
                    update = node_fn(state)
                    if isinstance(update, dict):
                        state.update(update)

                if current in self.conditional_edges:
                    router_fn, mapping = self.conditional_edges[current]
                    route_key = router_fn(state)
                    current = mapping.get(route_key, END)
                elif current in self.edges:
                    current = self.edges[current]
                else:
                    current = END
            return state

    class StateGraph:  # type: ignore[no-redef]
        """Deterministic StateGraph mirroring LangGraph's StateGraph API."""

        def __init__(self, state_schema: Any):
            self.state_schema = state_schema
            self.nodes: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
            self.edges: Dict[str, str] = {}
            self.conditional_edges: Dict[str, Any] = {}
            self.entry_point: Optional[str] = None

        def add_node(self, name: str, fn: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
            self.nodes[name] = fn

        def add_edge(self, source: str, target: str) -> None:
            if source == START:
                self.entry_point = target
            else:
                self.edges[source] = target

        def add_conditional_edges(
            self,
            source: str,
            condition_fn: Callable[[Dict[str, Any]], str],
            path_map: Dict[str, str],
        ) -> None:
            if source == START:
                # Special entry routing: resolve at invoke time via virtual __router__
                self.nodes["__entry_router__"] = lambda s: {}
                self.entry_point = "__entry_router__"
                self.conditional_edges["__entry_router__"] = (condition_fn, path_map)
            else:
                self.conditional_edges[source] = (condition_fn, path_map)

        def compile(self) -> _CompiledGraph:
            return _CompiledGraph(self.nodes, self.edges, self.conditional_edges, self.entry_point)


class FarmWorkflowState(TypedDict, total=False):
    """Structured shared state passed between all Krishi Mitra agents."""
    user_id: int
    intent: str
    user_query: str
    params: Dict[str, Any]

    # Shared Context & Intelligence Outputs
    farm_context: Dict[str, Any]
    crop_intelligence: Dict[str, Any]
    weather_intelligence: Dict[str, Any]
    soil_intelligence: Dict[str, Any]

    # Specialized Agent Outputs
    farm_plan: Dict[str, Any]
    input_plan: Dict[str, Any]
    market_intelligence: Dict[str, Any]
    financial_analysis: Dict[str, Any]
    suggested_tasks: List[Dict[str, Any]]

    # Transparency, Governance & Execution Trace
    missing_information: List[str]
    assumptions: List[str]
    data_sources: List[Dict[str, str]]
    agents_executed: List[str]
    agents_skipped: List[Dict[str, str]]
    safety_disclaimers: List[str]
    final_summary: str
    graph_backend: str
