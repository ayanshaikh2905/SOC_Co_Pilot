"""
soar/playbooks/data_exfiltration.py
-------------------------------------
Playbook: Data Exfiltration Response

Trigger: Anomalous DNS volume, large outbound data transfer, C2 beaconing
Steps:
  1. Block destination IP (exfil endpoint)
  2. Isolate source device
  3. Take forensic snapshot
  4. Revoke tokens for user
  5. Quarantine suspicious emails
  6. Notify analyst
  7. Create ITSM ticket
  8. Generate incident report
  9. Mark contained
"""

from .base import BasePlaybook, PlaybookStep


class DataExfiltrationPlaybook(BasePlaybook):
    name = "data_exfiltration_response"
    description = "Automated response to data exfiltration / C2 beaconing"
    applicable_scenarios = ["data_exfiltration", "c2_beaconing", "exfiltration"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        device = self.context.get("target_device", "UNKNOWN-DEVICE")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Block Exfiltration Destination IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Isolate Source Device",
                action="isolate_device",
                params={"device": device},
            ),
            PlaybookStep(
                name="Take Forensic Snapshot",
                action="take_snapshot",
                params={"device": device},
            ),
            PlaybookStep(
                name="Revoke User Tokens",
                action="revoke_token",
                params={"user": user},
            ),
            PlaybookStep(
                name="Quarantine Suspicious Emails",
                action="quarantine_email",
                params={},
            ),
            PlaybookStep(
                name="Notify SOC Analyst",
                action="notify_analyst",
                params={
                    "severity": "CRITICAL",
                    "message": (
                        f"Data exfiltration detected from {device} to {ip}. "
                        f"User: {user}. Device isolated, IP blocked."
                    ),
                    "channel": "SOC-Critical-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"Data Exfiltration — Incident {incident_id}",
                    "priority": "Critical",
                },
            ),
            PlaybookStep(
                name="Generate Incident Report",
                action="generate_report",
                params={},
            ),
            PlaybookStep(
                name="Mark Incident Contained",
                action="mark_contained",
                params={},
            ),
        ]
