"""
api/models.py
-------------
Pydantic models for API request/response bodies.
These are separate from the engine data models to keep
API contracts stable even if internal models evolve.
"""

from pydantic import BaseModel, Field
from typing import Optional


class AlertResponse(BaseModel):
    IncidentId: int
    AlertTitle: str
    Category: str
    MitreTechniques: Optional[str]
    SuspicionLevel: float
    IpAddress: Optional[str]
    DeviceName: Optional[str]
    AccountUpn: Optional[str]
    CountryCode: Optional[str]
    IncidentGrade: str


class DetectionFlagResponse(BaseModel):
    rule_name: str
    severity: str
    description: str


class IncidentListItem(BaseModel):
    """Lightweight incident summary for the list endpoint."""
    IncidentId: int
    IncidentGrade: str
    alert_count: int
    max_suspicion: float
    unique_ip_count: int
    unique_country_count: int
    flag_count: int
    highest_severity: str
    categories: list[str]
    mitre_techniques: list[str]


class IncidentDetailResponse(BaseModel):
    """Full incident with all alerts and detection flags."""
    IncidentId: int
    IncidentGrade: str
    alert_count: int
    max_suspicion: float
    unique_ips: list[str]
    unique_devices: list[str]
    unique_accounts: list[str]
    unique_countries: list[str]
    categories: list[str]
    mitre_techniques: list[str]
    alerts: list[AlertResponse]
    flags: list[DetectionFlagResponse]
    highest_severity: str


class AffectedAsset(BaseModel):
    asset_type: str
    asset_id: str

class LLMSummaryResponse(BaseModel):
    """Response from the /summarize endpoint."""
    IncidentId: int
    situation_summary: str
    confidence_level: str
    confidence_justification: str
    most_likely_scenario: str
    affected_assets: list[AffectedAsset] | list[str]
    recommended_remediation: list[str]
    escalation_priority: str
    parse_error: Optional[str] = None


class PaginationMeta(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int


class IncidentListResponse(BaseModel):
    meta: PaginationMeta
    incidents: list[IncidentListItem]
