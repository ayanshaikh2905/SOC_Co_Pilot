"""
agents/base.py
--------------
Base agent class and shared types for the multi-agent SOC system.

All agents follow the same interface:
  - receive a shared AgentState
  - perform their analysis
  - return an updated AgentState

This makes them composable in a LangGraph graph.
"""

from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum


class AgentStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    DONE = "done"
    ERROR = "error"


@dataclass
class AgentState:
    """
    Shared state passed between all agents in the LangGraph graph.
    Each agent reads from and writes to this state.
    """
    # Input
    incident_id: int = 0
    incident_data: dict = field(default_factory=dict)   # FlaggedIncident as dict
    user_query: Optional[str] = None                     # Optional analyst question

    # Threat Intelligence results
    ti_results: dict = field(default_factory=dict)       # ip → enrichment data
    ti_summary: str = ""

    # Threat Hunter results
    hunter_findings: list[dict] = field(default_factory=list)
    hunter_summary: str = ""

    # MITRE Agent results
    mitre_techniques: list[dict] = field(default_factory=list)
    mitre_summary: str = ""

    # Risk Assessment results
    risk_score: float = 0.0
    risk_label: str = "Unknown"      # Low | Medium | High | Critical
    risk_confidence: float = 0.0
    risk_summary: str = ""
    priority: int = 3                # 1=Critical, 2=High, 3=Medium, 4=Low

    # SHAP / ML Explanation
    ml_explanation: dict = field(default_factory=dict)

    # Response Agent results (SOAR)
    playbook_result: Optional[dict] = None
    response_summary: str = ""

    # Final Report
    report: str = ""
    executive_summary: str = ""
    timeline: list[dict] = field(default_factory=list)

    # Agent status tracking (for WS dashboard)
    agent_statuses: dict[str, str] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def mark_agent(self, agent_name: str, status: AgentStatus):
        self.agent_statuses[agent_name] = status.value
        try:
            from api.state import broadcast_agent_progress
            broadcast_agent_progress(self.incident_id, agent_name, status.value)
        except Exception:
            pass

    def add_error(self, agent_name: str, error: str):
        self.errors.append(f"[{agent_name}] {error}")
        self.agent_statuses[agent_name] = AgentStatus.ERROR.value
        try:
            from api.state import broadcast_agent_progress
            broadcast_agent_progress(self.incident_id, agent_name, AgentStatus.ERROR.value, error)
        except Exception:
            pass
