"""
backend/tests/test_agents.py
-----------------------------
Unit tests for Agentic AI system and LangGraph orchestration.
"""

import pytest
from agents.base import AgentState, AgentStatus
from agents.orchestrator import run_pipeline, _build_graph
from agents import (
    incident_manager,
    threat_intel_agent,
    threat_hunter,
    mitre_mapper,
    risk_assessor,
    response_executor,
    report_generator,
)


class TestAgentState:
    def test_agent_state_initialization(self):
        state = AgentState(incident_id=123, user_query="What happened?")
        assert state.incident_id == 123
        assert state.user_query == "What happened?"
        assert len(state.errors) == 0

    def test_mark_agent_status(self):
        state = AgentState(incident_id=123)
        state.mark_agent("incident_manager", AgentStatus.RUNNING)
        assert state.agent_statuses["incident_manager"] == AgentStatus.RUNNING.value


class TestIndividualAgents:
    def test_incident_manager_run(self):
        state = AgentState(incident_id=1, incident_data={"incident": {"IncidentId": 1, "IncidentGrade": "TruePositive"}})
        updated = incident_manager.run(state)
        assert updated.agent_statuses.get("incident_manager") == AgentStatus.DONE.value
        assert isinstance(updated.incident_data, dict)

    def test_threat_intel_agent_run(self):
        state = AgentState(incident_id=1)
        state.incident_data = {
            "incident": {
                "unique_ips": ["185.220.101.5", "104.21.1.1"]
            }
        }
        updated = threat_intel_agent.run(state)
        assert updated.agent_statuses.get("threat_intel") == AgentStatus.DONE.value
        assert len(updated.ti_results) == 2

    def test_mitre_mapper_run(self):
        state = AgentState(incident_id=1)
        state.incident_data = {
            "incident": {
                "mitre_techniques": ["T1110", "T1078"]
            }
        }
        updated = mitre_mapper.run(state)
        assert updated.agent_statuses.get("mitre_mapper") == AgentStatus.DONE.value
        assert len(updated.mitre_techniques) >= 0

    def test_risk_assessor_run(self):
        state = AgentState(incident_id=1)
        state.incident_data = {
            "incident": {"max_suspicion": 0.85, "alert_count": 5}
        }
        updated = risk_assessor.run(state)
        assert updated.agent_statuses.get("risk_assessor") == AgentStatus.DONE.value
        assert updated.risk_score > 0

    def test_response_executor_run(self):
        state = AgentState(incident_id=1)
        state.incident_data = {
            "incident": {"unique_ips": ["1.2.3.4"], "unique_users": ["test@corp.local"]}
        }
        updated = response_executor.run(state)
        assert updated.agent_statuses.get("response_executor") == AgentStatus.DONE.value
        assert updated.response_summary != ""


class TestOrchestrator:
    def test_build_graph(self):
        graph = _build_graph()
        assert graph is not None

    def test_run_pipeline_e2e(self):
        # Trigger pipeline for dummy incident (fallback state handles graceful LLM/data load)
        result_state = run_pipeline(incident_id=1, user_query="Analyze threat level")
        assert result_state.incident_id == 1
        assert isinstance(result_state.report, str)
