"""
agents/orchestrator.py
-----------------------
LangGraph Multi-Agent Orchestrator

Defines the SOC analysis workflow as a directed StateGraph:

  incident_manager → threat_intel → threat_hunter → mitre_mapper
                   → risk_assessor → response_executor → report_generator → END

Each node is a function: AgentState → AgentState.
The graph runs sequentially (can be parallelized later for TI + Hunter).
"""

import logging
from typing import Any

from agents.base import AgentState

logger = logging.getLogger(__name__)

# ── Try to import LangGraph — fall back to simple sequential runner ───────────
try:
    from langgraph.graph import StateGraph, END  # type: ignore
    _LANGGRAPH_AVAILABLE = True
except ImportError:
    _LANGGRAPH_AVAILABLE = False
    logger.warning("LangGraph not available — using sequential fallback runner")


# ── Agent imports ─────────────────────────────────────────────────────────────
from agents import (
    incident_manager,
    threat_intel_agent,
    threat_hunter,
    mitre_mapper,
    risk_assessor,
    response_executor,
    report_generator,
)


# ── LangGraph wrapper helpers ─────────────────────────────────────────────────
# LangGraph requires dict state, but our AgentState is a dataclass.
# These thin wrappers convert between the two.

def _to_dict(state: AgentState) -> dict:
    import dataclasses
    return dataclasses.asdict(state)


def _from_dict(d: dict) -> AgentState:
    return AgentState(**d)


def _wrap(fn):
    """Wrap an agent run() function for LangGraph (dict ↔ dataclass)."""
    def wrapped(state_dict: dict) -> dict:
        state = _from_dict(state_dict)
        updated = fn(state)
        return _to_dict(updated)
    wrapped.__name__ = fn.__name__ if hasattr(fn, "__name__") else str(fn)
    return wrapped


# ── Build the LangGraph StateGraph ───────────────────────────────────────────

def _build_graph():
    """Build and compile the LangGraph StateGraph."""
    from langgraph.graph import StateGraph, END  # type: ignore
    import dataclasses

    # LangGraph needs a TypedDict schema; we use the dataclass fields
    fields = {f.name: Any for f in dataclasses.fields(AgentState)}
    from typing import TypedDict
    DictState = TypedDict("DictState", fields)  # type: ignore

    graph = StateGraph(DictState)

    graph.add_node("incident_manager",   _wrap(incident_manager.run))
    graph.add_node("threat_intel",       _wrap(threat_intel_agent.run))
    graph.add_node("threat_hunter",      _wrap(threat_hunter.run))
    graph.add_node("mitre_mapper",       _wrap(mitre_mapper.run))
    graph.add_node("risk_assessor",      _wrap(risk_assessor.run))
    graph.add_node("response_executor",  _wrap(response_executor.run))
    graph.add_node("report_generator",   _wrap(report_generator.run))

    graph.set_entry_point("incident_manager")
    graph.add_edge("incident_manager",  "threat_intel")
    graph.add_edge("threat_intel",      "threat_hunter")
    graph.add_edge("threat_hunter",     "mitre_mapper")
    graph.add_edge("mitre_mapper",      "risk_assessor")
    graph.add_edge("risk_assessor",     "response_executor")
    graph.add_edge("response_executor", "report_generator")
    graph.add_edge("report_generator",  END)

    return graph.compile()


def _sequential_runner(state: AgentState) -> AgentState:
    """Fallback sequential runner when LangGraph is unavailable."""
    pipeline = [
        incident_manager.run,
        threat_intel_agent.run,
        threat_hunter.run,
        mitre_mapper.run,
        risk_assessor.run,
        response_executor.run,
        report_generator.run,
    ]
    for fn in pipeline:
        try:
            state = fn(state)
        except Exception as e:
            logger.error(f"Agent {fn.__name__} failed: {e}")
            state.errors.append(f"[{fn.__name__}] {e}")
    return state


# ── Public API ────────────────────────────────────────────────────────────────

def run_pipeline(incident_id: int, user_query: str = "") -> AgentState:
    """
    Run the full multi-agent SOC analysis pipeline for an incident.

    Parameters
    ----------
    incident_id : int
        The IncidentId to analyse.
    user_query : str
        Optional analyst question to include in the report.

    Returns
    -------
    AgentState
        Fully populated state after all agents have run.
    """
    import dataclasses

    state = AgentState(incident_id=incident_id, user_query=user_query)

    if _LANGGRAPH_AVAILABLE:
        try:
            graph = _build_graph()
            result_dict = graph.invoke(_to_dict(state))
            return _from_dict(result_dict)
        except Exception as e:
            logger.error(f"LangGraph pipeline failed, falling back: {e}")

    # Fallback
    return _sequential_runner(state)
