"""
agents/mitre_mapper.py
-----------------------
MITRE ATT&CK Mapper Agent

Responsibilities:
  - Extract all MITRE technique IDs from incident alerts
  - Enrich each technique with Name, Tactic, and Description from the ATT&CK knowledge base
  - Build a structured technique list for the frontend
  - Summarize the attack chain using LLM

Reads:  state.incident_data
Writes: state.mitre_techniques, state.mitre_summary
"""

import logging
from agents.base import AgentState, AgentStatus
from agents.llm_client import ask

logger = logging.getLogger(__name__)

# ── Embedded ATT&CK mini-KB (most common SOC techniques) ─────────────────────
# Full details: https://attack.mitre.org/techniques/

_MITRE_KB: dict[str, dict] = {
    "T1059": {"name": "Command and Scripting Interpreter", "tactic": "Execution",
              "description": "Adversaries may abuse command and script interpreters to execute commands."},
    "T1078": {"name": "Valid Accounts", "tactic": "Initial Access",
              "description": "Adversaries may obtain and abuse credentials to gain initial/persistent access."},
    "T1003": {"name": "OS Credential Dumping", "tactic": "Credential Access",
              "description": "Adversaries may dump credentials to obtain account login and credential material."},
    "T1055": {"name": "Process Injection", "tactic": "Defense Evasion",
              "description": "Adversaries inject code into processes to evade defenses and elevate privileges."},
    "T1021": {"name": "Remote Services", "tactic": "Lateral Movement",
              "description": "Adversaries may use remote services to move between systems."},
    "T1076": {"name": "Remote Desktop Protocol", "tactic": "Lateral Movement",
              "description": "Adversaries may use RDP to laterally move between systems."},
    "T1070": {"name": "Indicator Removal", "tactic": "Defense Evasion",
              "description": "Adversaries may delete or alter artifacts to evade detection."},
    "T1486": {"name": "Data Encrypted for Impact", "tactic": "Impact",
              "description": "Adversaries may encrypt data on target systems to disrupt operations (ransomware)."},
    "T1041": {"name": "Exfiltration Over C2 Channel", "tactic": "Exfiltration",
              "description": "Adversaries may steal data by exfiltrating it over C2 channels."},
    "T1110": {"name": "Brute Force", "tactic": "Credential Access",
              "description": "Adversaries may try many passwords to gain access to accounts."},
    "T1566": {"name": "Phishing", "tactic": "Initial Access",
              "description": "Adversaries may send phishing messages to gain access to victim systems."},
    "T1190": {"name": "Exploit Public-Facing Application", "tactic": "Initial Access",
              "description": "Adversaries may attempt to exploit a weakness in a public-facing application."},
    "T1071": {"name": "Application Layer Protocol", "tactic": "Command and Control",
              "description": "Adversaries may communicate using OSI application layer protocols to avoid detection."},
    "T1053": {"name": "Scheduled Task/Job", "tactic": "Persistence",
              "description": "Adversaries may abuse task scheduling to execute programs at startup."},
    "T1547": {"name": "Boot or Logon Autostart Execution", "tactic": "Persistence",
              "description": "Adversaries may configure system settings to automatically execute a program."},
    "T1082": {"name": "System Information Discovery", "tactic": "Discovery",
              "description": "Adversaries may attempt to gather details about the operating system and hardware."},
    "T1083": {"name": "File and Directory Discovery", "tactic": "Discovery",
              "description": "Adversaries may enumerate files and directories to gather information."},
    "T1057": {"name": "Process Discovery", "tactic": "Discovery",
              "description": "Adversaries may attempt to get information about running processes."},
    "T1016": {"name": "System Network Configuration Discovery", "tactic": "Discovery",
              "description": "Adversaries may look for details about the network configuration."},
    "T1560": {"name": "Archive Collected Data", "tactic": "Collection",
              "description": "Adversaries may compress data to make it portable before exfiltration."},
}


def _extract_techniques(incident: dict) -> list[str]:
    """Extract unique MITRE technique IDs from all incident alerts."""
    techs: set[str] = set()
    alerts = incident.get("incident", {}).get("alerts", [])
    for alert in alerts:
        raw = alert.get("MitreTechniques", "") or ""
        for t in raw.replace(",", ";").split(";"):
            t = t.strip()
            if t.startswith("T") and len(t) >= 5:
                techs.add(t)
    return sorted(techs)


def run(state: AgentState) -> AgentState:
    """LangGraph node: MITRE ATT&CK Mapping."""
    state.mark_agent("mitre_mapper", AgentStatus.RUNNING)
    logger.info(f"[MITRE Agent] Starting for incident {state.incident_id}")

    try:
        technique_ids = _extract_techniques(state.incident_data)

        enriched = []
        for tid in technique_ids:
            kb_entry = _MITRE_KB.get(tid, {})
            enriched.append({
                "id": tid,
                "name": kb_entry.get("name", tid),
                "tactic": kb_entry.get("tactic", "Unknown"),
                "description": kb_entry.get("description", "No description available."),
                "url": f"https://attack.mitre.org/techniques/{tid}/",
            })

        state.mitre_techniques = enriched

        if not enriched:
            state.mitre_summary = "No MITRE ATT&CK techniques identified in this incident."
            state.mark_agent("mitre_mapper", AgentStatus.DONE)
            return state

        # Build tactic chain
        tactics = list(dict.fromkeys(t["tactic"] for t in enriched))
        tech_list = ", ".join(f"{t['id']} ({t['name']})" for t in enriched[:8])

        prompt = (
            f"You are a MITRE ATT&CK expert. Describe the attack chain for Incident "
            f"{state.incident_id} in 2-3 sentences.\n\n"
            f"Techniques observed: {tech_list}\n"
            f"Tactic progression: {' → '.join(tactics)}\n\n"
            f"Explain what the attacker likely intended and how the attack progressed."
        )
        state.mitre_summary = ask(prompt, system="You are a concise ATT&CK framework expert.")

        logger.info(f"[MITRE Agent] Mapped {len(enriched)} techniques across {len(tactics)} tactics")
        state.mark_agent("mitre_mapper", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[MITRE Agent] Error: {e}")
        state.add_error("mitre_mapper", str(e))
        state.mitre_summary = f"MITRE mapping failed: {e}"

    return state
