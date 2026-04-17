"""
api/routers/alerts.py
---------------------
GET /alerts — list all ingested raw alerts with optional filters.
"""

from fastapi import APIRouter, Query
from typing import Optional
from math import ceil

from api.models import AlertResponse, PaginationMeta
from api.state import get_flagged_incidents
from pydantic import BaseModel


class AlertListResponse(BaseModel):
    meta: PaginationMeta
    alerts: list[AlertResponse]


router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=AlertListResponse, summary="List all ingested alerts")
def list_alerts(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    category: Optional[str] = Query(default=None, description="Filter by Category"),
    incident_id: Optional[int] = Query(default=None, description="Filter by IncidentId"),
    min_suspicion: float = Query(default=0.0, ge=0.0, le=1.0),
):
    """
    Returns all ingested alerts (flattened from all incidents).
    Supply incident_id to see only alerts for a specific incident.
    """
    # Flatten all alerts from all FlaggedIncidents
    all_alerts = []
    for fi in get_flagged_incidents():
        for alert in fi.incident.alerts:
            all_alerts.append(alert)

    # Apply filters
    if incident_id is not None:
        all_alerts = [a for a in all_alerts if a.IncidentId == incident_id]
    if category:
        all_alerts = [a for a in all_alerts if a.Category.lower() == category.lower()]
    if min_suspicion > 0.0:
        all_alerts = [a for a in all_alerts if a.SuspicionLevel >= min_suspicion]

    total = len(all_alerts)
    total_pages = ceil(total / page_size) if total > 0 else 1
    start = (page - 1) * page_size
    end = start + page_size

    return AlertListResponse(
        meta=PaginationMeta(total=total, page=page, page_size=page_size, total_pages=total_pages),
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
            for a in all_alerts[start:end]
        ],
    )
