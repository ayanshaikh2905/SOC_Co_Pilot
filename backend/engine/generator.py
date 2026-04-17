"""
engine/generator.py
-------------------
Continuously generates synthetic security alerts simulating a real enterprise
environment. Pushes generated alerts into the globally accessible streaming pipeline.
"""

import asyncio
import logging
import random
import time
from typing import List

from data.schema import Alert

logger = logging.getLogger(__name__)

# Re-use some reference data
ALERT_TEMPLATES = [
    ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"]),
    ("Password Spray Attack Detected", "CredentialAccess", ["T1110"]),
    ("Malicious PowerShell Execution", "Execution", ["T1059"]),
    ("Phishing Email Link Clicked", "InitialAccess", ["T1566"]),
    ("C2 Beaconing Detected", "CommandAndControl", ["T1071"]),
    ("Lateral Movement via SMB", "LateralMovement", ["T1021"]),
    ("Credential Dumping Attempt", "CredentialAccess", ["T1003"]),
    ("Anomalous DNS Query Volume", "Exfiltration", ["T1048"]),
    ("New Admin Account Created", "Persistence", ["T1136"]),
    ("Malware Detected on Endpoint", "DefenseEvasion", ["T1027"]),
]

SCENARIOUS = {
    "bruteforce": [
        ("Brute Force on Login Page", "CredentialAccess", ["T1110"]),
        ("Brute Force on Login Page", "CredentialAccess", ["T1110"]),
        ("Brute Force on Login Page", "CredentialAccess", ["T1110"]),
        ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"]),
    ],
    "lateral_movement": [
        ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"]),
        ("Remote Desktop Login from New Country", "LateralMovement", ["T1021", "T1078"]),
        ("Credential Dumping Attempt", "CredentialAccess", ["T1003"]),
        ("Lateral Movement via SMB", "LateralMovement", ["T1021"]),
    ],
    "ransomware": [
        ("Phishing Email Link Clicked", "InitialAccess", ["T1566"]),
        ("Malicious PowerShell Execution", "Execution", ["T1059"]),
        ("Shadow Copy Deletion Detected", "Impact", ["T1490"]),
        ("Ransomware File Encryption", "Impact", ["T1486"]),
    ],
    "token_theft": [
        ("Phishing Email Link Clicked", "InitialAccess", ["T1566"]),
        ("Token Theft via OAuth", "InitialAccess", ["T1528"]),
        ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"]),
        ("Email Rule Created for Forwarding", "Collection", ["T1114"]),
    ]
}

DEVICES = [f"WKSTN-{i:04d}" for i in range(1, 80)]
ACCOUNTS = [f"user{i:03d}@corp.local" for i in range(1, 40)]
IPS_PER_REGION = {
    "US": ["104.21.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(20)],
    "RU": ["185.220.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(10)],
    "CN": ["101.32.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(10)],
    "DE": ["91.66.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(8)],
    "BR": ["177.67.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(8)],
    "IN": ["49.36.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(8)],
    "NL": ["185.107.{}.{}".format(random.randint(0,255), random.randint(1,254)) for _ in range(6)],
}

_next_incident_id = 90000

def generate_noise_alert() -> Alert:
    """Generate a single low-level noise alert."""
    global _next_incident_id
    incident_id = _next_incident_id
    _next_incident_id += 1

    title, category, techniques = random.choice(ALERT_TEMPLATES)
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
        IncidentGrade="Unknown"
    )

def generate_attack_scenario(scenario_name: str) -> List[Alert]:
    """Generate a cohesive set of alerts representing an attack."""
    global _next_incident_id
    incident_id = _next_incident_id
    _next_incident_id += 1

    if scenario_name not in SCENARIOUS:
        logger.warning(f"Unknown scenario {scenario_name}, defaulting to bruteforce")
        scenario_name = "bruteforce"

    templates = SCENARIOUS[scenario_name]
    
    # Attack characteristics
    home_country = "US"
    attacker_country = random.choice(["RU", "CN", "BR"])
    
    target_account = random.choice(ACCOUNTS)
    target_device1 = random.choice(DEVICES)
    target_device2 = random.choice(DEVICES)
    attacker_ip = random.choice(IPS_PER_REGION[attacker_country])
    internal_ip = random.choice(IPS_PER_REGION[home_country])
    
    alerts = []
    for i, (title, category, techniques) in enumerate(templates):
        # Escalate suspicion as the attack progresses
        base_suspicion = 0.5 + (0.1 * i)
        suspicion = min(1.0, round(random.uniform(base_suspicion, base_suspicion + 0.2), 2))
        
        # Decide IP based on the title context
        if "Login" in title or "Phishing" in title or "Token" in title:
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
            IncidentGrade="TruePositive"
        ))
        
    return alerts

# The callback to push alerts into the engine
_alert_callback = None

def set_alert_callback(callback):
    global _alert_callback
    _alert_callback = callback

async def simulation_loop():
    """Background task that continuously drives the simulation."""
    logger.info("Starting SOC simulation loop...")
    while True:
        # Sleep for a short random interval (1 to 3 seconds) for realistic traffic
        await asyncio.sleep(random.uniform(1.0, 3.0))
        
        if _alert_callback is None:
            continue
            
        # 30% chance of a real attack scenario to ensure plenty of critical alerts
        if random.random() < 0.30:
            scenario = random.choice(list(SCENARIOUS.keys()))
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
