"""
soar/playbooks/lateral_movement.py
------------------------------------
Playbook: Lateral Movement Response

Trigger: Same account on multiple devices, SMB lateral movement, Pass-the-Hash
Steps:
  1. Isolate pivot device
  2. Block internal IPs used for movement
  3. Disable compromised user account
  4. Revoke all session tokens
  5. Force password reset
  6. Notify analyst
  7. Create ITSM ticket
  8. Generate incident report
  9. Mark contained
"""

from .base import BasePlaybook, PlaybookStep


class LateralMovementPlaybook(BasePlaybook):
    name = "lateral_movement_response"
    description = "Automated response to lateral movement / credential theft"
    applicable_scenarios = ["lateral_movement", "credential_theft", "pass_the_hash"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        device = self.context.get("target_device", "UNKNOWN-DEVICE")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Isolate Pivot Device",
                action="isolate_device",
                params={"device": device},
            ),
            PlaybookStep(
                name="Block Source IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Disable Compromised Account",
                action="disable_user",
                params={"user": user},
            ),
            PlaybookStep(
                name="Revoke All Session Tokens",
                action="revoke_token",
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
                    "message": (
                        f"Lateral movement detected. User {user} seen on "
                        f"multiple devices. Device {device} isolated."
                    ),
                    "channel": "SOC-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"Lateral Movement — Incident {incident_id}",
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
