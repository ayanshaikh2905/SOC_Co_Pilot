"""
agents/response_executor.py
-----------------------------
Response Executor Agent (SOAR Integration)

Responsibilities:
  - Select the appropriate SOAR playbook based on incident scenario
  - Execute the playbook
  - Store the execution result in state

Reads:  state.incident_data, state.risk_label
Writes: state.playbook_result, state.response_summary
"""

import logging
from agents.base import AgentState, AgentStatus
from agents.llm_client import ask

logger = logging.getLogger(__name__)

# ── Scenario detection heuristics ────────────────────────────────────────────

_CATEGORY_SCENARIO_MAP = {
    "impact":               "ransomware",
    "ransomware":           "ransomware",
    "credentialaccess":     "bruteforce",
    "bruteforce":           "bruteforce",
    "lateralmovement":      "lateral_movement",
    "exfiltration":         "data_exfiltration",
    "privilegeescalation":  "privilege_escalation",
    "collection":           "data_exfiltration",
}


def _detect_scenario(incident: dict) -> str:
    """Infer playbook scenario from incident alert categories."""
    alerts = incident.get("incident", {}).get("alerts", [])
    categories = [
        (a.get("Category", "") or "").lower().replace(" ", "").replace("_", "")
        for a in alerts
    ]
    for cat in categories:
        for key, scenario in _CATEGORY_SCENARIO_MAP.items():
            if key in cat:
                return scenario
    return "bruteforce"   # safe default


def run(state: AgentState) -> AgentState:
    """LangGraph node: Automated Response (SOAR)."""
    state.mark_agent("response_executor", AgentStatus.RUNNING)
    logger.info(f"[Response Agent] Starting for incident {state.incident_id}")

    try:
        incident = state.incident_data
        scenario = _detect_scenario(incident)

        # Extract context for SOAR executor
        inc = incident.get("incident", {})
        alerts = inc.get("alerts", [])
        rep_alert = alerts[0] if alerts else {}

        context = {
            "incident_id": state.incident_id,
            "attacker_ip": rep_alert.get("IpAddress", "unknown"),
            "target_user": rep_alert.get("AccountName", "unknown@corp.local"),
            "target_device": rep_alert.get("DeviceName", "UNKNOWN-DEVICE"),
            "risk_label": state.risk_label,
        }

        from soar.executor import soar_executor
        result = soar_executor.run(
            incident_id=state.incident_id,
            scenario=scenario,
            context=context,
        )

        state.playbook_result = result.to_dict()

        # LLM response summary
        step_summary = "\n".join(
            f"  - {s['name']}: {s['status']} — {s.get('result', '')}"
            for s in result.to_dict().get("steps", [])[:5]
        )
        prompt = (
            f"You are a SOC incident responder. Summarize the automated response "
            f"for Incident {state.incident_id} in 2 sentences.\n\n"
            f"Playbook: {result.to_dict()['playbook_name']}\n"
            f"Scenario: {scenario}\n"
            f"Status: {result.to_dict()['status']}\n"
            f"Steps executed:\n{step_summary}\n\n"
            f"Confirm what was done and any follow-up actions needed."
        )
        state.response_summary = ask(prompt, system="You are a concise incident response analyst.")

        logger.info(
            f"[Response Agent] Playbook '{scenario}' executed: "
            f"{result.to_dict()['status']}"
        )
        state.mark_agent("response_executor", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[Response Agent] Error: {e}")
        state.add_error("response_executor", str(e))
        state.response_summary = f"Automated response failed: {e}"

    return state
