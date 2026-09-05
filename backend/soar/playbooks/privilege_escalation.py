"""
soar/playbooks/privilege_escalation.py
----------------------------------------
Playbook: Privilege Escalation Response

Trigger: New admin account created, UAC bypass, token impersonation
Steps:
  1. Disable newly created admin account
  2. Revert privilege changes (simulated)
  3. Isolate device where escalation occurred
  4. Disable original compromised user
  5. Force password reset
  6. Notify analyst
  7. Create ITSM ticket
  8. Generate report
  9. Mark contained
"""

from .base import BasePlaybook, PlaybookStep


class PrivilegeEscalationPlaybook(BasePlaybook):
    name = "privilege_escalation_response"
    description = "Automated response to privilege escalation attacks"
    applicable_scenarios = ["privilege_escalation", "new_admin", "persistence"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        device = self.context.get("target_device", "UNKNOWN-DEVICE")
        incident_id = self.incident_id

        # Simulate a newly created rogue admin account name
        rogue_admin = f"svc.admin.{user.split('@')[0]}"

        return [
            PlaybookStep(
                name="Disable Rogue Admin Account",
                action="disable_user",
                params={"user": rogue_admin},
            ),
            PlaybookStep(
                name="Isolate Compromised Device",
                action="isolate_device",
                params={"device": device},
            ),
            PlaybookStep(
                name="Revoke Escalated Tokens",
                action="revoke_token",
                params={"user": user},
            ),
            PlaybookStep(
                name="Disable Original Compromised User",
                action="disable_user",
                params={"user": user},
            ),
            PlaybookStep(
                name="Force Password Reset",
                action="reset_password",
                params={"user": user},
            ),
            PlaybookStep(
                name="Block Attacker IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Notify SOC Analyst",
                action="notify_analyst",
                params={
                    "severity": "CRITICAL",
                    "message": (
                        f"Privilege escalation on {device}. "
                        f"Rogue admin '{rogue_admin}' created by {user}. "
                        "Account disabled and device isolated."
                    ),
                    "channel": "SOC-Critical-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"Privilege Escalation — Incident {incident_id}",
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
