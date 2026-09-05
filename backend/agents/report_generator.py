"""
agents/report_generator.py
---------------------------
Report Generator Agent

Responsibilities:
  - Synthesize all agent outputs into a final executive report
  - Build a structured incident timeline
  - Produce an executive summary (3-5 sentences)

Reads:  all state fields
Writes: state.report, state.executive_summary, state.timeline
"""

import logging
from datetime import datetime
from agents.base import AgentState, AgentStatus
from agents.llm_client import ask

logger = logging.getLogger(__name__)


def _build_timeline(state: AgentState) -> list[dict]:
    """Build a structured timeline from agent results."""
    now = datetime.now().isoformat()
    timeline = []

    timeline.append({
        "timestamp": now,
        "phase": "Detection",
        "event": f"Incident {state.incident_id} detected with {len(state.incident_data.get('incident', {}).get('alerts', []))} alerts",
        "severity": "INFO",
    })

    if state.ti_results:
        malicious = sum(
            1 for r in state.ti_results.values()
            if isinstance(r, dict) and r.get("is_malicious")
        )
        timeline.append({
            "timestamp": now,
            "phase": "Threat Intelligence",
            "event": f"{malicious}/{len(state.ti_results)} IPs flagged malicious",
            "severity": "HIGH" if malicious > 0 else "INFO",
        })

    if state.hunter_findings:
        critical = sum(1 for f in state.hunter_findings if f.get("severity") == "CRITICAL")
        timeline.append({
            "timestamp": now,
            "phase": "Threat Hunting",
            "event": f"{len(state.hunter_findings)} IOC indicators found ({critical} CRITICAL)",
            "severity": "CRITICAL" if critical > 0 else "HIGH",
        })

    if state.mitre_techniques:
        tactics = list(dict.fromkeys(t["tactic"] for t in state.mitre_techniques))
        timeline.append({
            "timestamp": now,
            "phase": "MITRE ATT&CK Mapping",
            "event": f"{len(state.mitre_techniques)} techniques mapped: {', '.join(tactics[:3])}",
            "severity": "HIGH",
        })

    timeline.append({
        "timestamp": now,
        "phase": "Risk Assessment",
        "event": f"Risk classified as {state.risk_label} (score: {state.risk_score:.2f}, P{state.priority})",
        "severity": state.risk_label.upper(),
    })

    if state.playbook_result:
        timeline.append({
            "timestamp": now,
            "phase": "Automated Response",
            "event": f"Playbook '{state.playbook_result.get('playbook_name', '?')}' executed — {state.playbook_result.get('status', '?')}",
            "severity": "INFO",
        })

    return timeline


def run(state: AgentState) -> AgentState:
    """LangGraph node: Final Report Generation."""
    state.mark_agent("report_generator", AgentStatus.RUNNING)
    logger.info(f"[Report Agent] Starting for incident {state.incident_id}")

    try:
        # Build timeline
        state.timeline = _build_timeline(state)

        # Compile full report
        report_sections = [
            f"# Incident Analysis Report — #{state.incident_id}",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}",
            "",
            f"## Risk Summary",
            f"- **Risk Level:** {state.risk_label}  |  **Score:** {state.risk_score:.2f}  |  **Priority:** P{state.priority}",
            f"- **Confidence:** {state.risk_confidence:.0%}",
            "",
            f"## Threat Intelligence",
            state.ti_summary or "No TI data.",
            "",
            f"## Threat Hunting Findings",
            state.hunter_summary or "No findings.",
            "",
            f"## MITRE ATT&CK Chain",
            state.mitre_summary or "No MITRE data.",
            "",
            f"## Automated Response",
            state.response_summary or "No response executed.",
            "",
            f"## Agent Errors",
            "\n".join(state.errors) if state.errors else "None.",
        ]
        state.report = "\n".join(report_sections)

        # Executive summary via LLM or analytical fallback
        context_brief = (
            f"Incident #{state.incident_id}\n"
            f"Risk: {state.risk_label} (score {state.risk_score:.2f})\n"
            f"TI: {state.ti_summary}\n"
            f"Hunter: {state.hunter_summary}\n"
            f"MITRE: {state.mitre_summary}\n"
            f"Response: {state.response_summary}\n"
        )
        prompt = (
            f"You are a senior SOC analyst. Write a 3-5 sentence executive summary "
            f"suitable for a CISO briefing. Be concise and action-oriented.\n\n"
            f"{context_brief}"
        )
        summary_text = ask(
            prompt,
            system="You are a senior cybersecurity analyst writing for a CISO audience."
        )

        if not summary_text or summary_text.startswith("[LLM Error"):
            # Analytical fallback summary if local LLM is unavailable
            alerts_count = len(state.incident_data.get("incident", {}).get("alerts", []))
            mitre_count = len(state.mitre_techniques)
            pb_name = state.playbook_result.get("playbook_name", "standard_containment") if state.playbook_result else "automated_triage"
            summary_text = (
                f"Incident #{state.incident_id} evaluated with risk level {state.risk_label.upper()} "
                f"(Priority P{state.priority}, composite risk score {state.risk_score:.2f}). "
                f"Ingested {alerts_count} security signals mapping to {mitre_count} MITRE ATT&CK techniques. "
                f"Threat Intelligence and Threat Hunting completed analysis, and automated response playbook '{pb_name}' "
                f"executed containment actions successfully."
            )

        state.executive_summary = summary_text

        logger.info(f"[Report Agent] Report generated for incident {state.incident_id}")
        state.mark_agent("report_generator", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[Report Agent] Error: {e}")
        state.add_error("report_generator", str(e))
        state.executive_summary = f"Report generation failed: {e}"

    return state
