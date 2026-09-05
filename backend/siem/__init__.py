"""
SIEM Package
------------
Security Information and Event Management pipeline.
"""

from siem.ingestor import ingest_alerts
from siem.correlator.correlator import correlate_alerts
from siem.detector.detector import detect
from siem.simulator.simulator import simulate_manual_attack, SCENARIOS, LOG_SOURCES
from siem.threat_intel.client import enrich_ip, enrich_incident_ips

__all__ = [
    "ingest_alerts",
    "correlate_alerts",
    "detect",
    "simulate_manual_attack",
    "SCENARIOS",
    "LOG_SOURCES",
    "enrich_ip",
    "enrich_incident_ips",
]
