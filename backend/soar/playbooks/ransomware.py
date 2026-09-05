"""
soar/playbooks/ransomware.py
-----------------------------
Playbook: Ransomware Attack Response

Trigger: File encryption activity, shadow copy deletion, ransomware indicators
Steps:
  1. Isolate infected device immediately
  2. Take forensic snapshot before remediation
  3. Block C2 IP
  4. Disable compromised user
  5. Notify analyst with CRITICAL severity
  6. Create high-priority ITSM ticket
  7. Generate full incident report
  8. Mark incident contained
"""

from .base import BasePlaybook, PlaybookStep


class RansomwarePlaybook(BasePlaybook):
    name = "ransomware_response"
    description = "Automated response to ransomware / data encryption attacks"
    applicable_scenarios = ["ransomware", "data_encryption", "impact"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        device = self.context.get("target_device", "UNKNOWN-DEVICE")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Isolate Infected Device",
                action="isolate_device",
                params={"device": device},
            ),
            PlaybookStep(
                name="Take Forensic Snapshot",
                action="take_snapshot",
                params={"device": device},
            ),
            PlaybookStep(
                name="Block C2 IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Disable Compromised User",
                action="disable_user",
                params={"user": user},
            ),
            PlaybookStep(
                name="Revoke All Active Tokens",
                action="revoke_token",
                params={"user": user},
            ),
            PlaybookStep(
                name="Critical Analyst Notification",
                action="notify_analyst",
                params={
                    "severity": "CRITICAL",
                    "message": (
                        f"RANSOMWARE DETECTED on {device}. "
                        f"Device isolated. User {user} disabled. "
                        f"C2 IP {ip} blocked."
                    ),
                    "channel": "SOC-Critical-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"RANSOMWARE ATTACK — Incident {incident_id} — CRITICAL",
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
