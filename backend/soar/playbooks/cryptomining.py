"""
soar/playbooks/cryptomining.py
------------------------------
Playbook: Cryptomining Detection & Containment Response

Trigger: Cryptomining tool execution, connection to mining pool, spike in CPU utilization
Steps:
  1. Isolate infected host device from network
  2. Block outbound connection to cryptomining pool IP
  3. Capture forensic disk snapshot
  4. Force password reset for target account
  5. Notify SOC analyst
  6. Create ITSM ticket
  7. Generate incident report
  8. Mark incident contained
"""

from .base import BasePlaybook, PlaybookStep


class CryptominingPlaybook(BasePlaybook):
    name = "cryptomining_response"
    description = "Automated response to cryptomining malware, unauthorized miner processes, and mining pool traffic"
    applicable_scenarios = ["cryptomining", "unauthorized_miner", "coinminer"]

    def build_steps(self) -> list[PlaybookStep]:
        ip = self.context.get("attacker_ip", "unknown")
        user = self.context.get("target_user", "unknown@corp.local")
        device = self.context.get("target_device", "UNKNOWN-DEVICE")
        incident_id = self.incident_id

        return [
            PlaybookStep(
                name="Isolate Host Device",
                action="isolate_device",
                params={"device": device},
            ),
            PlaybookStep(
                name="Block Mining Pool IP",
                action="block_ip",
                params={"ip": ip},
            ),
            PlaybookStep(
                name="Take Forensic Disk Snapshot",
                action="take_snapshot",
                params={"device": device},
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
                    "message": f"Cryptominer process detected on {device} ({user}). Host isolated.",
                    "channel": "SOC-Alerts",
                },
            ),
            PlaybookStep(
                name="Create ITSM Ticket",
                action="create_ticket",
                params={
                    "title": f"Cryptomining Malware — Incident {incident_id}",
                    "priority": "Medium",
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
