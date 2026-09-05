"""
data/schema.py
--------------
Pydantic models that mirror the Microsoft Security Incident Prediction Dataset
fields used by this project.  All validation happens here so downstream
modules can trust the types they receive.
"""

from pydantic import BaseModel, Field
from typing import Optional


class Alert(BaseModel):
    """
    Represents a single security alert row from the dataset.

    Fields come directly from the GUIDE_Train.csv schema.
    Optional fields handle real-world missing-value situations.
    """

    IncidentId: int = Field(..., description="Unique identifier for the parent incident")
    AlertTitle: str = Field(..., description="Short descriptive title of the alert")
    Category: str = Field(default="Unknown", description="Alert category (e.g. Malware, Phishing)")
    MitreTechniques: Optional[str] = Field(
        default=None, description="Comma-separated MITRE ATT&CK technique IDs (e.g. 'T1078,T1059')"
    )
    SuspicionLevel: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Analyst-assigned suspicion score 0.0–1.0",
    )
    IpAddress: Optional[str] = Field(default=None, description="IP address associated with the alert")
    DeviceName: Optional[str] = Field(default=None, description="Hostname of the affected device")
    AccountUpn: Optional[str] = Field(default=None, description="User Principal Name of the account involved")
    CountryCode: Optional[str] = Field(default=None, description="ISO 3166-1 alpha-2 country code")
    IncidentGrade: str = Field(
        default="Unknown",
        description="Final classification: TruePositive | BenignPositive | FalsePositive | Unknown",
    )
    LogSource: Optional[str] = Field(
        default=None,
        description="Origin log source: authentication | firewall | edr | dns | cloud_audit | email | proxy",
    )


class Incident(BaseModel):
    """
    Aggregated view of all alerts sharing the same IncidentId.
    Built by engine/correlator.py.
    """

    IncidentId: int
    IncidentGrade: str
    alerts: list[Alert] = Field(default_factory=list)
    unique_ips: list[str] = Field(default_factory=list)
    unique_devices: list[str] = Field(default_factory=list)
    unique_accounts: list[str] = Field(default_factory=list)
    unique_countries: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    mitre_techniques: list[str] = Field(default_factory=list)
    max_suspicion: float = 0.0
    alert_count: int = 0


class DetectionFlag(BaseModel):
    """
    A fired detection rule attached to an Incident.
    Produced by engine/detector.py.
    """

    rule_name: str = Field(..., description="Machine-readable rule identifier")
    severity: str = Field(..., description="LOW | MEDIUM | HIGH | CRITICAL")
    description: str = Field(..., description="Human-readable explanation of why this rule fired")


class FlaggedIncident(BaseModel):
    """
    An Incident paired with any DetectionFlags it triggered.
    This is the primary object consumed by the LLM and API layers.
    """

    incident: Incident
    flags: list[DetectionFlag] = Field(default_factory=list)

    @property
    def is_flagged(self) -> bool:
        return len(self.flags) > 0

    @property
    def highest_severity(self) -> str:
        """Returns the worst severity across all flags."""
        order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        if not self.flags:
            return "NONE"
        return max(self.flags, key=lambda f: order.get(f.severity, 0)).severity
