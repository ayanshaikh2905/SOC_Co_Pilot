"""
llm/prompt_builder.py
---------------------
Constructs structured, context-rich prompts for the LLM summarization step.

SOC Concept
-----------
Prompt engineering in SOC automation ensures that the LLM acts as a
skilled analyst assistant: grounded in provided evidence, avoiding
speculation, and delivering actionable guidance in professional language.

The prompt follows a strict "data-in, structured-JSON-out" pattern so
that llm/parser.py can reliably extract the response fields.

Usage
-----
    from llm.prompt_builder import build_prompt
    prompt = build_prompt(flagged_incident)
"""

from data.schema import FlaggedIncident

# ── Severity → readable urgency label ─────────────────────────────────────
SEVERITY_LABEL = {
    "CRITICAL": "🔴 CRITICAL",
    "HIGH":     "🟠 HIGH",
    "MEDIUM":   "🟡 MEDIUM",
    "LOW":      "🟢 LOW",
    "NONE":     "⚪ NONE",
}

SYSTEM_PROMPT = """\
You are an expert Security Operations Center (SOC) analyst assistant.
Your role is to analyse security incident data and produce concise,
professional, actionable summaries strictly based on the provided data.

RULES:
- Base ALL analysis only on the data provided below.
- Do NOT invent attack details, actor names, or timelines not present in the data.
- Clearly state your confidence level (LOW / MEDIUM / HIGH).
- Use professional SOC language: concise, direct, technical.
- If data is insufficient to draw a conclusion, state that explicitly.
- Output ONLY valid JSON with no markdown fences or commentary.
"""

JSON_SCHEMA_DESCRIPTION = """\
Return a single JSON object with these exact keys:
{
  "situation_summary": "<1-3 sentence factual description of what happened>",
  "confidence_level": "<LOW | MEDIUM | HIGH>",
  "confidence_justification": "<1 sentence explaining confidence rating>",
  "most_likely_scenario": "<1-2 sentence description of the most probable attack scenario based on the data>",
  "affected_assets": [
    { "asset_type": "<IP|Device|Account>", "asset_id": "<value>" }
  ],
  "recommended_remediation": [
    "<Step 1: specific actionable remediation>",
    "<Step 2>",
    "<Step 3>"
  ],
  "escalation_priority": "<P1 | P2 | P3> - P1=immediate, P2=within 4h, P3=routine"
}
"""


def build_prompt(fi: FlaggedIncident) -> str:
    """
    Build a complete LLM prompt for a given FlaggedIncident.

    Parameters
    ----------
    fi : FlaggedIncident
        The incident + detection flags to summarise.

    Returns
    -------
    str — the full prompt string to send to the LLM.
    """
    incident = fi.incident

    # ── Section: Alert inventory ───────────────────────────────────────────
    alert_lines = []
    for i, alert in enumerate(incident.alerts, start=1):
        alert_lines.append(
            f"  [{i}] Title: {alert.AlertTitle} | "
            f"Category: {alert.Category} | "
            f"MITRE: {alert.MitreTechniques or 'N/A'} | "
            f"Suspicion: {alert.SuspicionLevel:.2f} | "
            f"IP: {alert.IpAddress or 'N/A'} | "
            f"Device: {alert.DeviceName or 'N/A'} | "
            f"Account: {alert.AccountUpn or 'N/A'} | "
            f"Country: {alert.CountryCode or 'N/A'}"
        )
    alerts_block = "\n".join(alert_lines)

    # ── Section: Detection flags ───────────────────────────────────────────
    if fi.flags:
        flag_lines = [
            f"  - [{SEVERITY_LABEL.get(f.severity, f.severity)}] {f.rule_name}: {f.description}"
            for f in fi.flags
        ]
        flags_block = "\n".join(flag_lines)
    else:
        flags_block = "  (No automated detection flags triggered)"

    # ── Section: Aggregated context ────────────────────────────────────────
    context_block = f"""\
  Incident Grade : {incident.IncidentGrade}
  Alert Count    : {incident.alert_count}
  Max Suspicion  : {incident.max_suspicion:.2f}
  Unique IPs     : {', '.join(incident.unique_ips) if incident.unique_ips else 'N/A'}
  Devices        : {', '.join(incident.unique_devices) if incident.unique_devices else 'N/A'}
  Accounts       : {', '.join(incident.unique_accounts) if incident.unique_accounts else 'N/A'}
  Countries      : {', '.join(incident.unique_countries) if incident.unique_countries else 'N/A'}
  MITRE Techniques: {', '.join(incident.mitre_techniques) if incident.mitre_techniques else 'N/A'}
  Categories     : {', '.join(incident.categories) if incident.categories else 'N/A'}"""

    # ── Assemble final prompt ──────────────────────────────────────────────
    prompt = f"""{SYSTEM_PROMPT}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INCIDENT DATA  (Incident ID: {incident.IncidentId})
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

AGGREGATED CONTEXT:
{context_block}

ALERTS ({incident.alert_count} total):
{alerts_block}

DETECTION FLAGS ({len(fi.flags)} triggered):
{flags_block}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TASK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{JSON_SCHEMA_DESCRIPTION}
"""
    return prompt.strip()
