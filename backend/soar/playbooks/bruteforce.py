"""
soar/playbooks/bruteforce.py
-----------------------------
Playbook: Brute Force Attack Response

Trigger: Multiple failed login attempts / password spray detection
Steps:
  1. Block attacker IP at firewall
  2. Disable targeted user account
  3. Force password reset
  4. Notify SOC analyst
  5. Create ITSM ticket
  6. Generate incident report
  7. Mark incident as contained
"""

from .base import BasePlaybook, PlaybookStep


class BruteForcePlaybook(BasePlaybook):
    name = "brute_force_response"
    description = "Automated response to brute force / password spray attacks"
    applicable_scenarios = ["bruteforce", "password_spray", "credential_access"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Block Attacker IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Disable Targeted Account",
                action="disable_user",
                params={"user": user},
            ),
            PlaybookStep(
                name="Force Password Reset",
                action="reset_password",
                params={"user": user},
            ),
            PlaybookStep(
                name="Notify SOC Analyst",
                action="notify_analyst",
                params={
                    "severity": "HIGH",
                    "message": f"Brute force attack on {user} from {ip}. Account disabled.",
                    "channel": "SOC-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"Brute Force Attack — Incident {incident_id}",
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
