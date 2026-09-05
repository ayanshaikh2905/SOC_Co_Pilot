"""
soar/playbooks/phishing_link.py
-------------------------------
Playbook: Phishing Email Link Click Response

Trigger: Phishing email clicked, malicious link opened, suspicious browser execution
Steps:
  1. Quarantine malicious email across organization
  2. Block malicious destination domain/IP
  3. Force password reset for target user
  4. Isolate user endpoint device if suspicious process spawned
  5. Notify SOC analyst
  6. Create ITSM ticket
  7. Mark incident contained
"""

from .base import BasePlaybook, PlaybookStep


class PhishingLinkPlaybook(BasePlaybook):
    name = "phishing_link_response"
    description = "Automated response to phishing email link clicks and credential harvesting"
    applicable_scenarios = ["phishing_link", "inbound_phish", "malicious_email"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        device = self.context.get("target_device", "UNKNOWN-DEVICE")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Quarantine Phishing Email",
                action="quarantine_email",
                params={"email_id": f"MSG-PHISH-{incident_id}"},
            ),
            PlaybookStep(
                name="Block Malicious URL / IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Force User Password Reset",
                action="reset_password",
                params={"user": user},
            ),
            PlaybookStep(
                name="Isolate User Device",
                action="isolate_device",
                params={"device": device},
            ),
            PlaybookStep(
                name="Notify SOC Analyst",
                action="notify_analyst",
                params={
                    "severity": "HIGH",
                    "message": f"Phishing link clicked by {user} on {device}. Host isolated.",
                    "channel": "SOC-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Incident Ticket",
                action="create_ticket",
                params={
                    "title": f"Phishing Link Clicked — Incident {incident_id}",
                    "priority": "High",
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
