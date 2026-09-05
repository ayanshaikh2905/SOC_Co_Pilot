"""
engine/correlator.py
--------------------
Groups validated Alert objects by IncidentId to form Incident objects.

SOC Concept
-----------
Alert correlation is central to any SIEM/SOAR platform.  Individual alerts
rarely tell the full story; correlation reveals attack chains, lateral
movement, and multi-stage campaigns invisible when viewing alerts in
isolation.

Usage
-----
    from engine.correlator import correlate_alerts
    incidents = correlate_alerts(alerts)  # List[Incident]
"""

import logging
from collections import defaultdict
from typing import List

from data.schema import Alert, Incident

logger = logging.getLogger(__name__)


def _clean_optional(value: str | None, empty_sentinel: str = "") -> str | None:
    """Return None for empty strings / sentinel values so we don't count them as real data."""
    if value is None or value.strip() == "" or value.strip() == empty_sentinel:
        return None
    return value.strip()


def correlate_alerts(alerts: List[Alert]) -> List[Incident]:
    """
    Group a flat list of Alert objects into Incident objects.

    Each Incident aggregates:
      - All alerts sharing the same IncidentId
      - Deduplicated IP addresses, device names, accounts, countries
      - All MITRE techniques observed across alerts
      - All alert categories
      - Maximum suspicion score across alerts

    Parameters
    ----------
    alerts : List[Alert]

    Returns
    -------
    List[Incident] sorted by IncidentId.
    """
    # ── Group alerts by IncidentId ─────────────────────────────────────────
    groups: dict[int, list[Alert]] = defaultdict(list)
    for alert in alerts:
        groups[alert.IncidentId].append(alert)

    incidents: List[Incident] = []

    for incident_id, group in groups.items():
        # Collect deduplicated sets
        ips: set[str] = set()
        devices: set[str] = set()
        accounts: set[str] = set()
        countries: set[str] = set()
        categories: set[str] = set()
        techniques: set[str] = set()
        max_suspicion = 0.0
        grade = "Unknown"

        for alert in group:
            ip = _clean_optional(alert.IpAddress)
            if ip:
                ips.add(ip)

            device = _clean_optional(alert.DeviceName)
            if device:
                devices.add(device)

            account = _clean_optional(alert.AccountUpn)
            if account:
                accounts.add(account)

            country = _clean_optional(alert.CountryCode)
            if country and country != "NAN":
                countries.add(country)

            if alert.Category and alert.Category != "Unknown":
                categories.add(alert.Category)

            # Parse comma-separated MITRE techniques
            if alert.MitreTechniques:
                for t in alert.MitreTechniques.split(","):
                    t = t.strip()
                    if t and t.startswith("T"):
                        techniques.add(t)

            if alert.SuspicionLevel > max_suspicion:
                max_suspicion = alert.SuspicionLevel

            # Take the first non-Unknown grade (they should all agree per incident)
            if alert.IncidentGrade != "Unknown" and grade == "Unknown":
                grade = alert.IncidentGrade

        incident = Incident(
            IncidentId=incident_id,
            IncidentGrade=grade,
            alerts=group,
            unique_ips=sorted(ips),
            unique_devices=sorted(devices),
            unique_accounts=sorted(accounts),
            unique_countries=sorted(countries),
            categories=sorted(categories),
            mitre_techniques=sorted(techniques),
            max_suspicion=round(max_suspicion, 3),
            alert_count=len(group),
        )
        incidents.append(incident)

    incidents.sort(key=lambda i: i.IncidentId)
    logger.info("Correlated %d alerts into %d incidents.", len(alerts), len(incidents))
    return incidents
