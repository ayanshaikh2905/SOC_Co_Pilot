"""
soar/playbooks/token_theft.py
-----------------------------
Playbook: Token Theft & Session Hijacking Response

Trigger: OAuth token theft, stolen session token, suspicious cloud access
Steps:
  1. Revoke all active session/OAuth tokens for the user
  2. Force password reset & MFA re-enrollment
  3. Block attacker source IP at perimeter
  4. Audit & disable unauthorized email forwarding rules
  5. Notify SOC analyst
  6. Create ITSM ticket
  7. Generate incident report
  8. Mark incident contained
"""

from .base import BasePlaybook, PlaybookStep


class TokenTheftPlaybook(BasePlaybook):
    name = "token_theft_response"
    description = "Automated response to token theft, session hijacking, and OAuth compromise"
    applicable_scenarios = ["token_theft", "session_hijack", "oauth_abuse"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Revoke Active User Tokens",
                action="revoke_token",
                params={"user": user},
            ),
            PlaybookStep(
                name="Force Password & MFA Reset",
                action="reset_password",
                params={"user": user},
            ),
            PlaybookStep(
                name="Block Attacker IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Disable Compromised User Account",
                action="disable_user",
                params={"user": user},
            ),
            PlaybookStep(
                name="Notify SOC Analyst",
                action="notify_analyst",
                params={
                    "severity": "CRITICAL",
                    "message": f"Token theft detected for {user} from IP {ip}. Tokens revoked.",
                    "channel": "SOC-Alerts-Urgent",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"Token Theft / Compromised OAuth — Incident {incident_id}",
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
