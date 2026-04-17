"""
engine/detector.py
------------------
Applies a set of SOC detection rules to each Incident and returns
a list of FlaggedIncident objects (Incident + triggered DetectionFlags).

SOC Concept
-----------
Detection rules encode analyst intuition and threat intelligence into
automatable logic.  Each rule maps to real adversary behaviours documented
in the MITRE ATT&CK framework.  Flagged incidents are prioritised for
human review, reducing alert fatigue.

Rules Implemented
-----------------
1. HIGH_SUSPICION       – Any alert has SuspicionLevel >= SUSPICION_THRESHOLD
2. MULTI_IP             – Incident involves >= MULTI_IP_THRESHOLD unique IPs
3. CROSS_DEVICE_ACCOUNT – Same account seen on >= 2 different devices
4. GEO_ANOMALY          – Incident spans >= 2 distinct countries
5. HIGH_RISK_MITRE      – At least one technique is in the high-risk set

Usage
-----
    from engine.detector import detect
    flagged = detect(incidents)   # List[FlaggedIncident]
"""

import logging
from collections import defaultdict
from typing import List

from data.schema import Alert, Incident, DetectionFlag, FlaggedIncident
from engine.ml_engine import predict_incident_grade

logger = logging.getLogger(__name__)

# ── Tunable thresholds ─────────────────────────────────────────────────────

SUSPICION_THRESHOLD: float = 0.7
"""Alerts with SuspicionLevel at or above this fire HIGH_SUSPICION."""

MULTI_IP_THRESHOLD: int = 3
"""Incidents with this many or more unique IPs fire MULTI_IP."""

# ── MITRE techniques considered high-risk in this SOC context ─────────────
# Reference: https://attack.mitre.org/
HIGH_RISK_TECHNIQUES = {
    "T1078",  # Valid Accounts (privilege abuse / compromised creds)
    "T1110",  # Brute Force
    "T1059",  # Command and Scripting Interpreter (execution)
    "T1566",  # Phishing (initial access)
    "T1071",  # Application Layer Protocol (C2)
    "T1003",  # OS Credential Dumping
    "T1486",  # Data Encrypted for Impact (ransomware)
    "T1190",  # Exploit Public-Facing Application
    "T1528",  # Steal Application Access Token
    "T1490",  # Inhibit System Recovery
}


# ── Individual rule functions ──────────────────────────────────────────────

def _rule_high_suspicion(incident: Incident) -> DetectionFlag | None:
    """
    Rule: HIGH_SUSPICION (CRITICAL)
    Fires when any alert in the incident has a suspicion score >= SUSPICION_THRESHOLD.
    High suspicion scores indicate analyst or ML confidence that the activity is
    malicious.  These incidents demand immediate triage.
    """
    if incident.max_suspicion >= SUSPICION_THRESHOLD:
        return DetectionFlag(
            rule_name="HIGH_SUSPICION",
            severity="CRITICAL",
            description=(
                f"One or more alerts have a suspicion score of {incident.max_suspicion:.2f} "
                f"(threshold: {SUSPICION_THRESHOLD}).  Immediate analyst review required."
            ),
        )
    return None


def _rule_multi_ip(incident: Incident) -> DetectionFlag | None:
    """
    Rule: MULTI_IP (HIGH)
    Fires when an incident involves 3 or more distinct source/destination IPs.
    This may indicate lateral movement, botnet activity, or a scanning phase
    of an attack campaign.
    """
    count = len(incident.unique_ips)
    if count >= MULTI_IP_THRESHOLD:
        return DetectionFlag(
            rule_name="MULTI_IP",
            severity="HIGH",
            description=(
                f"Incident involves {count} unique IP addresses "
                f"({', '.join(incident.unique_ips[:5])}{'...' if count > 5 else ''}). "
                "Multiple IPs may indicate lateral movement or distributed attack infrastructure."
            ),
        )
    return None


def _rule_cross_device_account(incident: Incident) -> DetectionFlag | None:
    """
    Rule: CROSS_DEVICE_ACCOUNT (HIGH)
    Fires when the same account UPN appears on 2 or more different devices.
    This is a strong indicator of credential theft (Pass-the-Hash, Pass-the-
    Ticket, or stolen tokens) being used for lateral movement.
    """
    # Build a mapping: account → set of devices seen on
    account_devices: dict[str, set[str]] = defaultdict(set)
    for alert in incident.alerts:
        if alert.AccountUpn and alert.DeviceName:
            account_devices[alert.AccountUpn].add(alert.DeviceName)

    offenders = {acc: devs for acc, devs in account_devices.items() if len(devs) >= 2}
    if offenders:
        details = "; ".join(
            f"{acc} on {len(devs)} devices" for acc, devs in offenders.items()
        )
        return DetectionFlag(
            rule_name="CROSS_DEVICE_ACCOUNT",
            severity="HIGH",
            description=(
                f"Account(s) observed across multiple devices in a single incident: {details}. "
                "Possible credential theft or stolen session token reuse (T1078 / T1021)."
            ),
        )
    return None


def _rule_geo_anomaly(incident: Incident) -> DetectionFlag | None:
    """
    Rule: GEO_ANOMALY (MEDIUM)
    Fires when activity in one incident is attributed to 2 or more countries.
    Simultaneous activity from geographically distant locations often indicates
    either impossible travel (compromised account) or distributed attack infrastructure.
    """
    count = len(incident.unique_countries)
    if count >= 2:
        return DetectionFlag(
            rule_name="GEO_ANOMALY",
            severity="MEDIUM",
            description=(
                f"Activity spans {count} countries: {', '.join(incident.unique_countries)}. "
                "Multi-country activity within a single incident may indicate impossible travel "
                "or distributed attack infrastructure."
            ),
        )
    return None


def _rule_high_risk_mitre(incident: Incident) -> DetectionFlag | None:
    """
    Rule: HIGH_RISK_MITRE (HIGH)
    Fires when any MITRE ATT&CK technique in the incident belongs to the
    curated high-risk set.  These techniques have been chosen because they
    appear most frequently in high-impact breaches (ransomware, APT initial
    access, credential compromise).
    """
    matched = [t for t in incident.mitre_techniques if t in HIGH_RISK_TECHNIQUES]
    if matched:
        return DetectionFlag(
            rule_name="HIGH_RISK_MITRE",
            severity="HIGH",
            description=(
                f"Detected {len(matched)} high-risk MITRE ATT&CK technique(s): "
                f"{', '.join(matched)}.  These techniques are strongly associated "
                "with advanced threat actors and ransomware campaigns."
            ),
        )
    return None


def _rule_ml_prediction(incident: Incident) -> DetectionFlag | None:
    """
    Rule: ML_GRADE_PREDICTION (ML-based)
    Fires on every incident and attaches the ML model's verdict as a flag.
    Provides automated triage by predicting TruePositive, BenignPositive, or FalsePositive.
    """
    grade, confidence = predict_incident_grade(incident)
    if grade != "Unknown":
        severity = "HIGH" if grade == "TruePositive" else ("MEDIUM" if grade == "BenignPositive" else "LOW")
        return DetectionFlag(
            rule_name="ML_GRADE_PREDICTION",
            severity=severity,
            description=(
                f"ML Model predicts this incident as {grade} with {confidence*100:.1f}% confidence. "
                "This prediction is based on the Microsoft GUIDE dataset patterns."
            ),
        )
    return None


# ── Main detection function ────────────────────────────────────────────────

RULES = [
    _rule_high_suspicion,
    _rule_multi_ip,
    _rule_cross_device_account,
    _rule_geo_anomaly,
    _rule_high_risk_mitre,
    _rule_ml_prediction,
]


def detect(incidents: List[Incident]) -> List[FlaggedIncident]:
    """
    Apply all detection rules to a list of Incident objects.

    Each rule is applied independently; an incident can trigger any
    combination of flags.

    Parameters
    ----------
    incidents : List[Incident]
        Output of engine.correlator.correlate_alerts()

    Returns
    -------
    List[FlaggedIncident] — every incident paired with its detection flags.
    Sorted by flag count (most flagged incidents first) to aid triage.
    """
    results: List[FlaggedIncident] = []

    for incident in incidents:
        flags = []
        for rule_fn in RULES:
            flag = rule_fn(incident)
            if flag is not None:
                flags.append(flag)

        results.append(FlaggedIncident(incident=incident, flags=flags))

    # Sort: heavily flagged incidents first, then by max suspicion descending
    results.sort(
        key=lambda fi: (len(fi.flags), fi.incident.max_suspicion),
        reverse=True,
    )

    flagged_count = sum(1 for r in results if r.flags)
    logger.info(
        "Detection complete: %d/%d incidents flagged across %d rules.",
        flagged_count, len(incidents), len(RULES),
    )
    return results
