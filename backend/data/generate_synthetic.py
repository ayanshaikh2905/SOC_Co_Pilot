"""
data/generate_synthetic.py
--------------------------
Generates a realistic synthetic security incident CSV that mimics the
Microsoft Security Incident Prediction Dataset schema.

Run from the project root:
    python data/generate_synthetic.py

Output: data/raw/GUIDE_Train.csv  (2000 rows, ~150 incidents)
"""

import random
import csv
from pathlib import Path

random.seed(42)

OUTPUT_PATH = Path("data/raw/GUIDE_Train.csv")
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# ── Reference data reflecting real SOC scenarios ────────────────────────────

ALERT_TEMPLATES = [
    ("Suspicious Sign-in Activity", "InitialAccess", ["T1078"]),
    ("Password Spray Attack Detected", "CredentialAccess", ["T1110"]),
    ("Malicious PowerShell Execution", "Execution", ["T1059"]),
    ("Phishing Email Link Clicked", "InitialAccess", ["T1566"]),
    ("C2 Beaconing Detected", "CommandAndControl", ["T1071"]),
    ("Lateral Movement via SMB", "LateralMovement", ["T1021"]),
    ("Credential Dumping Attempt", "CredentialAccess", ["T1003"]),
    ("Ransomware File Encryption", "Impact", ["T1486"]),
    ("Anomalous DNS Query Volume", "Exfiltration", ["T1048"]),
    ("New Admin Account Created", "Persistence", ["T1136"]),
    ("Remote Desktop Login from New Country", "LateralMovement", ["T1021", "T1078"]),
    ("Malware Detected on Endpoint", "DefenseEvasion", ["T1027"]),
    ("Brute Force on Login Page", "CredentialAccess", ["T1110"]),
    ("Suspicious Scheduled Task", "Persistence", ["T1053"]),
    ("Data Exfiltration to External IP", "Exfiltration", ["T1041"]),
    ("Token Theft via OAuth", "InitialAccess", ["T1528"]),
    ("DLL Side-Loading Detected", "DefenseEvasion", ["T1574"]),
    ("Recon Port Scan from Internal Host", "Discovery", ["T1046"]),
    ("Email Rule Created for Forwarding", "Collection", ["T1114"]),
    ("Shadow Copy Deletion Detected", "Impact", ["T1490"]),
]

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
GRADES = ["TruePositive", "BenignPositive", "FalsePositive"]
GRADE_WEIGHTS = [0.55, 0.25, 0.20]


def random_ip_country():
    country = random.choice(list(IPS_PER_REGION.keys()))
    ip = random.choice(IPS_PER_REGION[country])
    return ip, country


def suspicion_for_grade(grade: str) -> float:
    if grade == "TruePositive":
        return round(random.uniform(0.55, 1.0), 2)
    elif grade == "BenignPositive":
        return round(random.uniform(0.25, 0.65), 2)
    else:
        return round(random.uniform(0.0, 0.35), 2)


def build_incident(incident_id: int, grade: str) -> list[dict]:
    """Create 2–8 correlated alerts for a single incident."""
    num_alerts = random.randint(2, 8)
    rows = []

    # Choose a "home" country + optionally inject a geo anomaly
    home_country, home_ip = random.choice(list(IPS_PER_REGION.keys())), None
    inject_geo_anomaly = (grade == "TruePositive") and (random.random() < 0.35)
    inject_multi_ip = (grade == "TruePositive") and (random.random() < 0.45)

    # Incident-level account (cross-device activity for TruePositive)
    pivot_account = random.choice(ACCOUNTS)
    pivot_device = random.choice(DEVICES)

    used_alerts = random.sample(ALERT_TEMPLATES, k=min(num_alerts, len(ALERT_TEMPLATES)))
    used_ips_for_incident = []

    for i, (title, category, techniques) in enumerate(used_alerts):
        ip, country = random_ip_country()

        # For multi-IP incidents, reuse some IPs but also add new ones
        if inject_multi_ip and len(used_ips_for_incident) >= 3:
            ip = random.choice(used_ips_for_incident)

        # Inject geo anomaly: first alert home, some later alerts foreign
        if inject_geo_anomaly and i > 0 and random.random() < 0.5:
            foreign = random.choice([c for c in IPS_PER_REGION if c != home_country])
            ip = random.choice(IPS_PER_REGION[foreign])
            country = foreign
        else:
            ip = random.choice(IPS_PER_REGION[home_country])
            country = home_country

        used_ips_for_incident.append(ip)

        # Some alerts share pivot_account across different devices (cross-device)
        account = pivot_account if (grade == "TruePositive" and random.random() < 0.5) else random.choice(ACCOUNTS)
        device = pivot_device if (random.random() < 0.3) else random.choice(DEVICES)

        rows.append({
            "IncidentId": incident_id,
            "AlertTitle": title,
            "Category": category,
            "MitreTechniques": ",".join(techniques),
            "SuspicionLevel": suspicion_for_grade(grade),
            "IpAddress": ip,
            "DeviceName": device,
            "AccountUpn": account,
            "CountryCode": country,
            "IncidentGrade": grade,
        })

    return rows


def generate(num_incidents: int = 200) -> None:
    grades = random.choices(GRADES, weights=GRADE_WEIGHTS, k=num_incidents)
    all_rows = []
    for inc_id, grade in enumerate(grades, start=10001):
        all_rows.extend(build_incident(inc_id, grade))

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "IncidentId", "AlertTitle", "Category", "MitreTechniques",
            "SuspicionLevel", "IpAddress", "DeviceName", "AccountUpn",
            "CountryCode", "IncidentGrade",
        ])
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"[+] Generated {len(all_rows)} alert rows across {num_incidents} incidents")
    print(f"    Saved to: {OUTPUT_PATH.resolve()}")


if __name__ == "__main__":
    generate()
