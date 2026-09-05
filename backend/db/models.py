"""
db/models.py
------------
SQLAlchemy ORM models for PostgreSQL database persistence.
Matches schema domain contracts in data/schema.py.
"""

from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from db.database import Base


class IncidentModel(Base):
    """Stores correlated incident metadata and analysis state."""
    __tablename__ = "incidents"

    IncidentId = Column(String(100), primary_key=True, index=True)
    title = Column(String(255), nullable=True)
    IncidentGrade = Column(String(50), default="FalsePositive")  # TruePositive, BenignPositive, FalsePositive
    max_suspicion = Column(Float, default=0.0)
    alert_count = Column(Integer, default=0)
    status = Column(String(50), default="OPEN")  # OPEN, IN_PROGRESS, CONTAINED, CLOSED
    
    unique_ips = Column(JSON, default=list)
    unique_devices = Column(JSON, default=list)
    unique_accounts = Column(JSON, default=list)
    unique_countries = Column(JSON, default=list)
    categories = Column(JSON, default=list)
    mitre_techniques = Column(JSON, default=list)

    # ML & Explainability
    shap_explanation = Column(JSON, nullable=True)
    
    # Agent Analysis & SOAR Outputs
    risk_score = Column(Float, default=0.0)
    agent_reports = Column(JSON, nullable=True)
    soar_executed = Column(Boolean, default=False)
    playbook_applied = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    alerts = relationship("AlertModel", back_populates="incident", cascade="all, delete-orphan")


class AlertModel(Base):
    """Stores raw correlated security alert events."""
    __tablename__ = "alerts"

    AlertId = Column(String(100), primary_key=True, index=True)
    IncidentId = Column(String(100), ForeignKey("incidents.IncidentId", ondelete="CASCADE"), nullable=False, index=True)
    AlertTitle = Column(String(255), nullable=False)
    Category = Column(String(100), nullable=True)
    LogSource = Column(String(100), nullable=True)
    SuspicionLevel = Column(Float, default=0.0)
    
    IpAddress = Column(String(45), nullable=True, index=True)
    DeviceName = Column(String(255), nullable=True)
    AccountUpn = Column(String(255), nullable=True)
    CountryCode = Column(String(10), nullable=True)
    
    MitreTechniques = Column(JSON, default=list)
    IncidentGrade = Column(String(50), default="FalsePositive")
    
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationships
    incident = relationship("IncidentModel", back_populates="alerts")


class ThreatIntelRecordModel(Base):
    """Stores enriched threat intelligence IP reputation records."""
    __tablename__ = "threat_intel_records"

    ip = Column(String(45), primary_key=True, index=True)
    is_malicious = Column(Boolean, default=False)
    abuse_confidence_score = Column(Integer, default=0)
    country_code = Column(String(10), default="")
    isp = Column(String(255), default="")
    usage_type = Column(String(100), default="")
    total_reports = Column(Integer, default=0)
    categories = Column(JSON, default=list)
    virustotal_detections = Column(Integer, default=0)
    threatfox_iocs = Column(JSON, default=list)
    source = Column(String(50), default="live")
    
    last_updated = Column(DateTime, default=datetime.utcnow)


class SOARActionLogModel(Base):
    """Audit log of executed SOAR playbook containment actions."""
    __tablename__ = "soar_action_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_id = Column(String(100), nullable=False, index=True)
    playbook_name = Column(String(100), nullable=False)
    action_name = Column(String(100), nullable=False)
    target = Column(String(255), nullable=False)
    status = Column(String(50), default="SUCCESS")  # SUCCESS, FAILED, SKIPPED
    details = Column(Text, nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow)
