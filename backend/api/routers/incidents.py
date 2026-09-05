"""
api/routers/incidents.py
------------------------
Endpoints for listing and retrieving correlated incidents.

GET /incidents          — paginated list with optional filters
GET /incidents/{id}     — full incident detail with alerts and detection flags
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from math import ceil

from api.models import (
    IncidentListResponse,
    IncidentListItem,
    IncidentDetailResponse,
    AlertResponse,
    DetectionFlagResponse,
    PaginationMeta,
)
from api.state import get_flagged_incidents

router = APIRouter(prefix="/incidents", tags=["Incidents"])


def _to_list_item(fi) -> IncidentListItem:
    """Convert FlaggedIncident → IncidentListItem (lightweight view)."""
    inc = fi.incident
    return IncidentListItem(
        IncidentId=inc.IncidentId,
        IncidentGrade=inc.IncidentGrade,
        alert_count=inc.alert_count,
        max_suspicion=inc.max_suspicion,
        unique_ip_count=len(inc.unique_ips),
        unique_country_count=len(inc.unique_countries),
        flag_count=len(fi.flags),
        highest_severity=fi.highest_severity,
        categories=inc.categories,
        mitre_techniques=inc.mitre_techniques,
    )


@router.get("", response_model=IncidentListResponse, summary="List all correlated incidents")
def list_incidents(
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    grade: Optional[str] = Query(default=None, description="Filter by IncidentGrade (TruePositive, BenignPositive, FalsePositive)"),
    flagged_only: bool = Query(default=False, description="Return only incidents with at least one detection flag"),
    min_suspicion: float = Query(default=0.0, ge=0.0, le=1.0, description="Minimum max_suspicion score"),
):
    """
    Returns a paginated list of all correlated incidents.

    Filters: grade, flagged_only, min_suspicion
    Sorted by flag count then max suspicion (highest risk first).
    """
    all_fi = get_flagged_incidents()

    # Apply filters
    filtered = all_fi
    if grade:
        filtered = [fi for fi in filtered if fi.incident.IncidentGrade.lower() == grade.lower()]
    if flagged_only:
        filtered = [fi for fi in filtered if fi.flags]
    if min_suspicion > 0.0:
        filtered = [fi for fi in filtered if fi.incident.max_suspicion >= min_suspicion]

    total = len(filtered)
    total_pages = ceil(total / page_size) if total > 0 else 1

    # Paginate
    start = (page - 1) * page_size
    end = start + page_size
    page_items = filtered[start:end]

    return IncidentListResponse(
        meta=PaginationMeta(total=total, page=page, page_size=page_size, total_pages=total_pages),
        incidents=[_to_list_item(fi) for fi in page_items],
    )


@router.get("/{incident_id}", response_model=IncidentDetailResponse, summary="Get full incident detail")
def get_incident(incident_id: int):
    """
    Returns the full detail for a specific incident including:
    - All correlated alerts
    - All triggered detection flags
    - Aggregated context (IPs, devices, accounts, countries, techniques)
    """
    all_fi = get_flagged_incidents()
    fi = next((fi for fi in all_fi if fi.incident.IncidentId == incident_id), None)

    if fi is None:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found.")

    inc = fi.incident
    return IncidentDetailResponse(
        IncidentId=inc.IncidentId,
        IncidentGrade=inc.IncidentGrade,
        alert_count=inc.alert_count,
        max_suspicion=inc.max_suspicion,
        unique_ips=inc.unique_ips,
        unique_devices=inc.unique_devices,
        unique_accounts=inc.unique_accounts,
        unique_countries=inc.unique_countries,
        categories=inc.categories,
        mitre_techniques=inc.mitre_techniques,
        alerts=[
            AlertResponse(
                IncidentId=a.IncidentId,
                AlertTitle=a.AlertTitle,
                Category=a.Category,
                MitreTechniques=a.MitreTechniques,
                SuspicionLevel=a.SuspicionLevel,
                IpAddress=a.IpAddress,
                DeviceName=a.DeviceName,
                AccountUpn=a.AccountUpn,
                CountryCode=a.CountryCode,
                IncidentGrade=a.IncidentGrade,
            )
            for a in inc.alerts
        ],
        flags=[
            DetectionFlagResponse(
                rule_name=f.rule_name,
                severity=f.severity,
                description=f.description,
            )
            for f in fi.flags
        ],
        highest_severity=fi.highest_severity,
    )

from siem.simulator.simulator import simulate_manual_attack
from siem.killchain import map_killchain, generate_kql, generate_sigma_rule


@router.post("/simulate/{scenario}", summary="Trigger a simulated attack scenario")
def trigger_simulation(scenario: str):
    """
    Manually triggers a specific attack scenario (e.g., 'bruteforce', 'lateral_movement', 'ransomware', 'token_theft').
    Alerts will be generated and broadcast over WebSocket immediately.
    """
    simulate_manual_attack(scenario)
    return {"status": "success", "scenario": scenario}


@router.get("/{incident_id}/threat-hunting", summary="Get KQL, Sigma Rules, and Cyber Kill Chain for incident")
def get_threat_hunting_artifacts(incident_id: int):
    """
    Returns Threat Hunting & Forensics artifacts for an incident:
      - Sentinel KQL Query
      - Sigma Rule YAML
      - Cyber Kill Chain 7-stage mapping
    """
    all_fi = get_flagged_incidents()
    fi = next((fi for fi in all_fi if fi.incident.IncidentId == incident_id), None)

    if fi is None:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found.")

    inc = fi.incident
    return {
        "incident_id": incident_id,
        "kql_query": generate_kql(inc),
        "sigma_rule": generate_sigma_rule(inc),
        "kill_chain": map_killchain(inc),
    }

