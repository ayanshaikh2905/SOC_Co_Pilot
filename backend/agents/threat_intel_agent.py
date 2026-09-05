"""
agents/threat_intel_agent.py
-----------------------------
Threat Intelligence Agent

Responsibilities:
  - Query VirusTotal / AbuseIPDB for all IPs in the incident
  - Determine if IPs are known malicious
  - Summarize threat intelligence findings

Reads:  state.incident_data (unique_ips)
Writes: state.ti_results, state.ti_summary
"""

import asyncio
import logging

from agents.base import AgentState, AgentStatus
from agents.llm_client import ask

logger = logging.getLogger(__name__)


def run(state: AgentState) -> AgentState:
    """LangGraph node: Threat Intelligence enrichment."""
    state.mark_agent("threat_intel", AgentStatus.RUNNING)
    logger.info(f"[TI Agent] Starting for incident {state.incident_id}")

    try:
        # Extract unique IPs from incident
        incident = state.incident_data
        ips = incident.get("incident", {}).get("unique_ips", [])

        if not ips:
            state.ti_summary = "No IPs found in incident for enrichment."
            state.mark_agent("threat_intel", AgentStatus.DONE)
            return state

        # Run threat intel enrichment
        from siem.threat_intel.client import enrich_incident_ips
        from utils.helpers import run_async_safely
        ti_results = run_async_safely(enrich_incident_ips(ips))
        state.ti_results = ti_results

        # Count malicious
        malicious_count = sum(
            1 for r in ti_results.values()
            if isinstance(r, dict) and r.get("is_malicious", False)
        )

        # Ask LLM to summarize
        ti_context = "\n".join(
            f"- IP {ip}: {'MALICIOUS' if r.get('is_malicious') else 'clean'}, "
            f"abuse_score={r.get('abuse_confidence_score', 'N/A')}, "
            f"country={r.get('country_code', '?')}, "
            f"ISP={r.get('isp', '?')}, "
            f"VT_detections={r.get('virustotal_detections', 0)}"
            for ip, r in ti_results.items()
            if isinstance(r, dict)
        )

        prompt = (
            f"You are a SOC Threat Intelligence analyst.\n"
            f"Summarize these threat intelligence results for Incident {state.incident_id}:\n\n"
            f"{ti_context}\n\n"
            f"Total IPs: {len(ips)}, Malicious: {malicious_count}\n\n"
            f"Provide a 2-3 sentence assessment of the threat landscape."
        )

        state.ti_summary = ask(prompt, system="You are a concise cybersecurity analyst.")

        logger.info(f"[TI Agent] Complete: {malicious_count}/{len(ips)} IPs flagged malicious")
        state.mark_agent("threat_intel", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[TI Agent] Error: {e}")
        state.add_error("threat_intel", str(e))
        state.ti_summary = f"Threat intelligence enrichment failed: {e}"

    return state
