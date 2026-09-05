"""
agents/risk_assessor.py
------------------------
Risk Assessor Agent

Responsibilities:
  - Compute a composite risk score (0.0–1.0) from multiple signals
  - Assign risk label: Low | Medium | High | Critical
  - Set incident priority (1=Critical → 4=Low)
  - Summarize risk posture

Reads:  state.incident_data, state.ti_results, state.hunter_findings, state.mitre_techniques
Writes: state.risk_score, state.risk_label, state.risk_confidence, state.risk_summary, state.priority
"""

import logging
from agents.base import AgentState, AgentStatus
from agents.llm_client import ask

logger = logging.getLogger(__name__)

# ── Weights for composite risk score ─────────────────────────────────────────
_W_SUSPICION     = 0.30
_W_MALICIOUS_IPS = 0.25
_W_HUNTER_CRIT   = 0.20
_W_MITRE_HIGH    = 0.15
_W_ALERT_COUNT   = 0.10

_HIGH_RISK_TACTICS = {"Impact", "Exfiltration", "Lateral Movement", "Persistence", "Credential Access"}


def _compute_risk(state: AgentState) -> tuple[float, float]:
    """
    Return (risk_score 0–1, confidence 0–1).
    """
    incident = state.incident_data.get("incident", {})
    alerts = incident.get("alerts", [])

    # 1. Max suspicion signal
    max_susp = incident.get("max_suspicion", 0.0)
    score_susp = float(max_susp)

    # 2. Malicious IP fraction
    ti = state.ti_results or {}
    total_ips = len(ti)
    malicious_ips = sum(
        1 for r in ti.values()
        if isinstance(r, dict) and r.get("is_malicious", False)
    )
    score_ti = (malicious_ips / total_ips) if total_ips > 0 else 0.0

    # 3. Critical hunter findings fraction
    findings = state.hunter_findings or []
    critical_findings = sum(1 for f in findings if f.get("severity") in ("CRITICAL", "HIGH"))
    score_hunter = min(critical_findings / 5.0, 1.0)  # cap at 5

    # 4. High-risk MITRE tactic presence
    techs = state.mitre_techniques or []
    high_risk_count = sum(1 for t in techs if t.get("tactic") in _HIGH_RISK_TACTICS)
    score_mitre = min(high_risk_count / 4.0, 1.0)

    # 5. Alert volume signal
    score_alerts = min(len(alerts) / 20.0, 1.0)  # normalize at 20 alerts = max

    composite = (
        _W_SUSPICION     * score_susp +
        _W_MALICIOUS_IPS * score_ti +
        _W_HUNTER_CRIT   * score_hunter +
        _W_MITRE_HIGH    * score_mitre +
        _W_ALERT_COUNT   * score_alerts
    )

    # Confidence: higher when more signals are available
    signals_available = sum([
        total_ips > 0,
        len(findings) > 0,
        len(techs) > 0,
        len(alerts) > 0,
    ])
    confidence = 0.5 + (signals_available / 4.0) * 0.5

    return round(composite, 3), round(confidence, 3)


def _label_and_priority(score: float) -> tuple[str, int]:
    if score >= 0.75:
        return "Critical", 1
    elif score >= 0.50:
        return "High", 2
    elif score >= 0.25:
        return "Medium", 3
    else:
        return "Low", 4


def run(state: AgentState) -> AgentState:
    """LangGraph node: Risk Assessment."""
    state.mark_agent("risk_assessor", AgentStatus.RUNNING)
    logger.info(f"[Risk Agent] Starting for incident {state.incident_id}")

    try:
        score, confidence = _compute_risk(state)
        label, priority = _label_and_priority(score)

        state.risk_score = score
        state.risk_label = label
        state.risk_confidence = confidence
        state.priority = priority

        # LLM risk summary
        prompt = (
            f"You are a SOC Risk Assessor. Provide a concise 2-sentence risk summary "
            f"for Incident {state.incident_id}.\n\n"
            f"Risk Score: {score:.2f}/1.00\n"
            f"Risk Label: {label}\n"
            f"Priority: P{priority}\n"
            f"Confidence: {confidence:.0%}\n"
            f"Hunter Findings: {len(state.hunter_findings)} IOC indicators\n"
            f"Malicious IPs: "
            f"{sum(1 for r in (state.ti_results or {}).values() if isinstance(r, dict) and r.get('is_malicious'))}"
            f" / {len(state.ti_results or {})}\n"
            f"MITRE Techniques: {len(state.mitre_techniques)} detected\n\n"
            f"State the risk level, business impact, and urgency."
        )
        state.risk_summary = ask(prompt, system="You are a precise, concise risk analyst.")

        logger.info(
            f"[Risk Agent] Score={score:.2f}, Label={label}, Priority=P{priority}, "
            f"Confidence={confidence:.0%}"
        )
        state.mark_agent("risk_assessor", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[Risk Agent] Error: {e}")
        state.add_error("risk_assessor", str(e))
        state.risk_summary = f"Risk assessment failed: {e}"

    return state
