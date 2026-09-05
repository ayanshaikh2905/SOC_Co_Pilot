"""
agents/threat_hunter.py
------------------------
Threat Hunter Agent

Responsibilities:
  - Scan incident alerts for behavioral IOCs (Indicators of Compromise)
  - Detect lateral movement, persistence, privilege escalation patterns
  - Summarize findings using LLM

Reads:  state.incident_data
Writes: state.hunter_findings, state.hunter_summary
"""

import logging
from agents.base import AgentState, AgentStatus
from agents.llm_client import ask

logger = logging.getLogger(__name__)

# ── IOC detection heuristics ─────────────────────────────────────────────────

_SUSPICIOUS_CATEGORIES = {
    "Collection",
    "CommandAndControl",
    "DefenseEvasion",
    "Exfiltration",
    "Impact",
    "InitialAccess",
    "LateralMovement",
    "Persistence",
    "PrivilegeEscalation",
}

_HIGH_RISK_TECHNIQUES = {
    "T1059",  # Command and Scripting Interpreter
    "T1078",  # Valid Accounts
    "T1003",  # OS Credential Dumping
    "T1055",  # Process Injection
    "T1076",  # RDP
    "T1021",  # Remote Services
    "T1070",  # Indicator Removal
    "T1486",  # Data Encrypted for Impact (ransomware)
    "T1041",  # Exfiltration over C2
    "T1110",  # Brute Force
}


def _hunt_alerts(incident: dict) -> list[dict]:
    """Scan alerts for behavioral IOCs."""
    findings = []
    alerts = incident.get("incident", {}).get("alerts", [])

    # Seen IPs, users, devices across alerts
    ips_seen: set = set()
    users_seen: set = set()
    devices_seen: set = set()

    for alert in alerts:
        category = alert.get("Category", "")
        techniques = alert.get("MitreTechniques", "") or ""
        suspicion = float(alert.get("SuspicionLevel", 0))
        ip = alert.get("IpAddress", "")
        user = alert.get("AccountName", "")
        device = alert.get("DeviceName", "")

        # Track lateral movement: same user, many IPs
        if ip:
            ips_seen.add(ip)
        if user:
            users_seen.add(user)
        if device:
            devices_seen.add(device)

        # Flag suspicious categories
        if category in _SUSPICIOUS_CATEGORIES:
            findings.append({
                "type": "suspicious_category",
                "severity": "HIGH" if suspicion > 0.7 else "MEDIUM",
                "description": f"Alert in category '{category}' with suspicion {suspicion:.2f}",
                "alert_id": alert.get("AlertId", "?"),
                "category": category,
            })

        # Flag high-risk MITRE techniques
        for tech in techniques.replace(",", ";").split(";"):
            tech = tech.strip()
            if tech in _HIGH_RISK_TECHNIQUES:
                findings.append({
                    "type": "high_risk_technique",
                    "severity": "CRITICAL",
                    "description": f"High-risk MITRE technique detected: {tech}",
                    "alert_id": alert.get("AlertId", "?"),
                    "technique": tech,
                })

    # Lateral movement signal
    if len(ips_seen) >= 3 and len(devices_seen) >= 2:
        findings.append({
            "type": "lateral_movement_indicator",
            "severity": "HIGH",
            "description": (
                f"Potential lateral movement: {len(users_seen)} user(s) across "
                f"{len(ips_seen)} IPs and {len(devices_seen)} devices."
            ),
        })

    return findings


def run(state: AgentState) -> AgentState:
    """LangGraph node: Threat Hunting."""
    state.mark_agent("threat_hunter", AgentStatus.RUNNING)
    logger.info(f"[Hunter Agent] Starting for incident {state.incident_id}")

    try:
        findings = _hunt_alerts(state.incident_data)
        state.hunter_findings = findings

        if not findings:
            state.hunter_summary = "No behavioral IOCs detected in this incident."
            state.mark_agent("threat_hunter", AgentStatus.DONE)
            return state

        # Summarize with LLM
        finding_text = "\n".join(
            f"- [{f['severity']}] {f['type']}: {f['description']}"
            for f in findings
        )
        prompt = (
            f"You are a SOC Threat Hunter. Summarize the following IOC findings "
            f"for Incident {state.incident_id} in 2-3 sentences:\n\n{finding_text}\n\n"
            f"Include recommended immediate actions."
        )
        state.hunter_summary = ask(prompt, system="You are a concise threat hunting analyst.")

        logger.info(f"[Hunter Agent] Found {len(findings)} IOC indicators")
        state.mark_agent("threat_hunter", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[Hunter Agent] Error: {e}")
        state.add_error("threat_hunter", str(e))
        state.hunter_summary = f"Threat hunting failed: {e}"

    return state
