"""
siem/simulator/simulator.py
---------------------------
Enhanced log simulator with 7 log sources and 8 attack scenarios.
Continuously generates synthetic security alerts and pushes them to the streaming pipeline.
"""

import asyncio
import logging
import random
import time
from typing import List

from data.schema import Alert

logger = logging.getLogger(__name__)

# ── 7 Log Sources ───────────────────────────────────────────────────────────
LOG_SOURCES = [
    "authentication",  # Active Directory / Okta logs
    "firewall",        # Network traffic / Firewall logs
    "edr",             # Endpoint agent logs
    "dns",             # DNS Server logs
    "cloud_audit",     # AWS CloudTrail / Cloud audit logs
    "email",           # Email Gateway logs
    "proxy",           # Web proxy / secure web gateway logs
]

# ── Alert Templates with Category, MITRE, LogSource mappings ─────────────────
ALERT_TEMPLATES = [
    ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"], "authentication"),
    ("Password Spray Attack Detected", "CredentialAccess", ["T1110"], "authentication"),
    ("Malicious PowerShell Execution", "Execution", ["T1059"], "edr"),
    ("Phishing Email Link Clicked", "InitialAccess", ["T1566"], "email"),
    ("C2 Beaconing Detected", "CommandAndControl", ["T1071"], "firewall"),
    ("Lateral Movement via SMB", "LateralMovement", ["T1021"], "firewall"),
    ("Credential Dumping Attempt", "CredentialAccess", ["T1003"], "edr"),
    ("Anomalous DNS Query Volume", "Exfiltration", ["T1048"], "dns"),
    ("New Admin Account Created", "Persistence", ["T1136"], "cloud_audit"),
    ("Malware Detected on Endpoint", "DefenseEvasion", ["T1027"], "edr"),
    ("Unusual Outbound Data Transfer", "Exfiltration", ["T1041"], "proxy"),
    ("DNS Tunneling for Exfiltration", "Exfiltration", ["T1048"], "dns"),
    ("UAC Bypass Attempt", "PrivilegeEscalation", ["T1548"], "edr"),
    ("Rogue Admin Role Assigned", "PrivilegeEscalation", ["T1078"], "cloud_audit"),
    ("Suspicious Cron Job Created", "Persistence", ["T1053"], "edr"),
    ("Cryptomining Tool Execution", "Impact", ["T1496"], "edr"),
    ("Connection to Cryptomining Pool", "Impact", ["T1496"], "proxy"),
]

# ── 8 Attack Scenarios (each has 3-5 stages) ──────────────────────────────────
SCENARIOS = {
    "bruteforce": [
        ("Brute Force on Login Page", "CredentialAccess", ["T1110"], "authentication"),
        ("Multiple Failed Sign-in Attempts", "CredentialAccess", ["T1110"], "authentication"),
        ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"], "authentication"),
    ],
    "lateral_movement": [
        ("Credential Dumping Attempt", "CredentialAccess", ["T1003"], "edr"),
        ("Lateral Movement via SMB", "LateralMovement", ["T1021"], "firewall"),
        ("Remote Desktop Login from New Country", "LateralMovement", ["T1021", "T1078"], "authentication"),
    ],
    "ransomware": [
        ("Phishing Email Link Clicked", "InitialAccess", ["T1566"], "email"),
        ("Malicious PowerShell Execution", "Execution", ["T1059"], "edr"),
        ("Shadow Copy Deletion Detected", "Impact", ["T1490"], "edr"),
        ("Ransomware File Encryption", "Impact", ["T1486"], "edr"),
    ],
    "token_theft": [
        ("Phishing Email Link Clicked", "InitialAccess", ["T1566"], "email"),
        ("Token Theft via OAuth", "InitialAccess", ["T1528"], "cloud_audit"),
        ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"], "authentication"),
        ("Email Rule Created for Forwarding", "Collection", ["T1114"], "email"),
    ],
    "data_exfiltration": [
        ("C2 Beaconing Detected", "CommandAndControl", ["T1071"], "firewall"),
        ("Anomalous DNS Query Volume", "Exfiltration", ["T1048"], "dns"),
        ("Unusual Outbound Data Transfer", "Exfiltration", ["T1041"], "proxy"),
    ],
    "privilege_escalation": [
        ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"], "authentication"),
        ("UAC Bypass Attempt", "PrivilegeEscalation", ["T1548"], "edr"),
        ("New Admin Account Created", "Persistence", ["T1136"], "cloud_audit"),
    ],
    "phishing_link": [
        ("Inbound Phishing Email Identified", "InitialAccess", ["T1566"], "email"),
        ("Phishing Email Link Clicked", "InitialAccess", ["T1566"], "email"),
        ("Suspicious Process Spawned from Browser", "Execution", ["T1059"], "edr"),
    ],
    "cryptomining": [
        ("Cryptomining Tool Execution", "Impact", ["T1496"], "edr"),
        ("High CPU Usage Alert", "Impact", ["T1496"], "edr"),
        ("Connection to Cryptomining Pool", "Impact", ["T1496"], "proxy"),
    ]
}

DEVICES = [f"WKSTN-{i:04d}" for i in range(1, 80)]
ACCOUNTS = [f"user{i:03d}@corp.local" for i in range(1, 40)]
IPS_PER_REGION = {
    "US": ["104.21.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(20)],
    "RU": ["185.220.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(10)],
    "CN": ["101.32.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(10)],
    "DE": ["91.66.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(8)],
    "BR": ["177.67.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(8)],
    "IN": ["49.36.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(8)],
    "NL": ["185.107.{}.{}".format(random.randint(0, 255), random.randint(1, 254)) for _ in range(6)],
}

_next_incident_id = 90000

def generate_noise_alert() -> Alert:
    """Generate a single low-level noise alert."""
    global _next_incident_id
    incident_id = _next_incident_id
    _next_incident_id += 1

    title, category, techniques, source = random.choice(ALERT_TEMPLATES)
    country = random.choice(list(IPS_PER_REGION.keys()))
    ip = random.choice(IPS_PER_REGION[country])
    account = random.choice(ACCOUNTS)
    device = random.choice(DEVICES)

    return Alert(
        IncidentId=incident_id,
        AlertTitle=title,
        Category=category,
        MitreTechniques=";".join(techniques),
        SuspicionLevel=round(random.uniform(0.1, 0.4), 2),
        IpAddress=ip,
        DeviceName=device,
        AccountUpn=account,
        CountryCode=country,
        IncidentGrade="Unknown",
        LogSource=source
    )

def generate_attack_scenario(scenario_name: str) -> List[Alert]:
    """Generate a cohesive set of alerts representing an attack."""
    global _next_incident_id
    incident_id = _next_incident_id
    _next_incident_id += 1

    if scenario_name not in SCENARIOS:
        logger.warning(f"Unknown scenario {scenario_name}, defaulting to bruteforce")
        scenario_name = "bruteforce"

    templates = SCENARIOS[scenario_name]

    # Attack characteristics
    home_country = "US"
    attacker_country = random.choice(["RU", "CN", "BR"])

    target_account = random.choice(ACCOUNTS)
    target_device1 = random.choice(DEVICES)
    target_device2 = random.choice(DEVICES)
    attacker_ip = random.choice(IPS_PER_REGION[attacker_country])
    internal_ip = random.choice(IPS_PER_REGION[home_country])

    alerts = []
    for i, (title, category, techniques, source) in enumerate(templates):
        # Escalate suspicion as the attack progresses
        base_suspicion = 0.5 + (0.1 * i)
        suspicion = min(1.0, round(random.uniform(base_suspicion, base_suspicion + 0.2), 2))

        # Decide IP based on the title context or log source
        if source in ("authentication", "email", "cloud_audit") or "Login" in title or "Phishing" in title or "Token" in title:
            ip = attacker_ip
            country = attacker_country
        else:
            ip = internal_ip
            country = home_country

        # Decide device
        if "Lateral Movement" in title:
            device = target_device2
        else:
            device = target_device1

        alerts.append(Alert(
            IncidentId=incident_id,
            AlertTitle=title,
            Category=category,
            MitreTechniques=",".join(techniques),
            SuspicionLevel=suspicion,
            IpAddress=ip,
            DeviceName=device,
            AccountUpn=target_account,
            CountryCode=country,
            IncidentGrade="TruePositive",
            LogSource=source
        ))

    return alerts

# The callback to push alerts into the engine
_alert_callback = None

def set_alert_callback(callback):
    global _alert_callback
    _alert_callback = callback

async def simulation_loop():
    """Background task that continuously drives the simulation."""
    logger.info("Starting SOC simulation loop with 7 log sources and 8 attack types...")
    while True:
        # Sleep for a short random interval (1 to 3 seconds) for realistic traffic
        await asyncio.sleep(random.uniform(1.0, 3.0))

        if _alert_callback is None:
            continue

        # 30% chance of a real attack scenario to ensure plenty of critical alerts
        if random.random() < 0.30:
            scenario = random.choice(list(SCENARIOS.keys()))
            logger.info(f"Generating attack scenario: {scenario}")
            alerts = generate_attack_scenario(scenario)
            for alert in alerts:
                _alert_callback(alert)
                await asyncio.sleep(0.3)  # Slight delay between alerts in an attack
        else:
            alert = generate_noise_alert()
            _alert_callback(alert)

def simulate_manual_attack(scenario_name: str):
    """Entry point for manual attack generation from frontend."""
    if _alert_callback:
        alerts = generate_attack_scenario(scenario_name)
        # We process them immediately (no asyncio sleep)
        for alert in alerts:
            _alert_callback(alert)
