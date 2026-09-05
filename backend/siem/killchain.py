"""
siem/killchain.py
------------------
Cyber Security Intelligence & Threat Hunting Generator.

Provides:
  - Lockheed Martin Cyber Kill Chain stage mapping
  - Microsoft Sentinel KQL (Kusto Query Language) auto-generator
  - Sigma Rule YAML auto-generator
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

# Lockheed Martin Cyber Kill Chain mapping based on MITRE & Category
KILLCHAIN_STAGES = {
  "Reconnaissance": ["T1595", "T1592", "Scanning", "Anomalous DNS Query Volume"],
  "Weaponization": ["T1566", "Phishing Email Link Clicked", "Inbound Phishing Email Identified"],
  "Delivery": ["T1566", "T1189", "Phishing", "InitialAccess"],
  "Exploitation": ["T1059", "T1190", "UAC Bypass Attempt", "Malicious PowerShell Execution"],
  "Installation": ["T1027", "T1053", "Malware Detected on Endpoint", "Suspicious Cron Job Created"],
  "Command & Control": ["T1071", "C2 Beaconing Detected", "Connection to Cryptomining Pool"],
  "Actions on Objectives": ["T1048", "T1041", "T1486", "T1003", "T1496", "Credential Dumping Attempt", "Lateral Movement via SMB", "Unusual Outbound Data Transfer", "Ransomware File Encryption", "Cryptomining Tool Execution"],
}


def map_killchain(incident: Any) -> List[Dict[str, Any]]:
    """Map an incident's alerts to Cyber Kill Chain stages."""
    alerts = getattr(incident, "alerts", [])
    all_techs = [t for a in alerts if hasattr(a, "MitreTechniques") and a.MitreTechniques for t in a.MitreTechniques.replace(",", ";").split(";")]
    all_titles = [a.AlertTitle for a in alerts if hasattr(a, "AlertTitle")]
    all_categories = [a.Category for a in alerts if hasattr(a, "Category")]

    results = []
    for stage, indicators in KILLCHAIN_STAGES.items():
        matched = []
        for ind in indicators:
          for t in all_techs:
              if ind.lower() in t.lower() and t not in matched:
                  matched.append(t)
          for title in all_titles:
              if ind.lower() in title.lower() and title not in matched:
                  matched.append(title)
          for cat in all_categories:
              if ind.lower() in cat.lower() and cat not in matched:
                  matched.append(cat)
        
        results.append({
            "stage": stage,
            "active": len(matched) > 0,
            "matched_indicators": matched[:3],
        })
    return results


def generate_kql(incident: Any) -> str:
    """Generate Microsoft Sentinel KQL query for incident threat hunting."""
    inc_id = getattr(incident, "IncidentId", "UNKNOWN")
    ips = getattr(incident, "unique_ips", [])
    devices = getattr(incident, "unique_devices", [])
    accounts = getattr(incident, "unique_accounts", [])

    ip_str = ", ".join(f"'{ip}'" for ip in ips) if ips else "'10.0.0.1'"
    device_str = ", ".join(f"'{d}'" for d in devices) if devices else "'WKSTN-001'"
    account_str = ", ".join(f"'{a}'" for a in accounts) if accounts else "'user@corp.local'"

    kql = f"""// Microsoft Sentinel Threat Hunting Query for Incident #{inc_id}
// Generated automatically by SOC Co-Pilot
SecurityAlert
| where TimeGenerated >= ago(7d)
| where IPAddress in ({ip_str}) or Computer in ({device_str}) or AccountCustomEntity in ({account_str})
| project TimeGenerated, AlertName, AlertSeverity, Computer, IPAddress, AccountCustomEntity, Entities
| order by TimeGenerated desc"""

    return kql


def generate_sigma_rule(incident: Any) -> str:
    """Generate Sigma Rule YAML definition for cross-SIEM threat detection."""
    inc_id = getattr(incident, "IncidentId", 0)
    alerts = getattr(incident, "alerts", [])
    rep_alert = max(alerts, key=lambda a: getattr(a, "SuspicionLevel", 0)) if alerts else None
    
    title = rep_alert.AlertTitle if rep_alert else "Suspicious Activity"
    category = rep_alert.Category if rep_alert else "ThreatDetection"
    techs = [t.strip() for a in alerts if hasattr(a, "MitreTechniques") and a.MitreTechniques for t in a.MitreTechniques.replace(",", ";").split(";")]
    tech_lines = "\n".join(f"    - attack.{t.lower()}" for t in techs[:4]) if techs else "    - attack.t1078"

    sigma = f"""title: Threat Detection - Incident #{inc_id} ({title})
id: soc-copilot-{inc_id}
status: experimental
description: Auto-generated Sigma rule for threat hunting related to {category}
author: SOC Co-Pilot Autonomous AI
date: {logger.name}
tags:
{tech_lines}
logsource:
    category: {category.lower()}
    product: windows
detection:
    selection:
        EventID:
            - 4624
            - 4625
            - 4688
    condition: selection
falsepositives:
    - Administrative maintenance scripts
level: high"""

    return sigma
