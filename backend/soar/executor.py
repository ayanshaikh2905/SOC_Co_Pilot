"""
soar/executor.py
-----------------
Main SOAR orchestrator.

Responsibilities:
  - Map incoming incident scenarios to the correct playbook
  - Execute the playbook and return a PlaybookResult
  - Maintain an execution history for the dashboard
  - Emit WebSocket events after each step (if connected)

Usage:
    from soar.executor import SOARExecutor
    executor = SOARExecutor()
    result = executor.run(incident_id=1234, scenario="bruteforce", context={...})
"""

import logging
from typing import Optional

from soar.playbooks.base import PlaybookResult, BasePlaybook
from soar.playbooks.bruteforce import BruteForcePlaybook
from soar.playbooks.ransomware import RansomwarePlaybook
from soar.playbooks.lateral_movement import LateralMovementPlaybook
from soar.playbooks.data_exfiltration import DataExfiltrationPlaybook
from soar.playbooks.privilege_escalation import PrivilegeEscalationPlaybook
from soar.playbooks.token_theft import TokenTheftPlaybook
from soar.playbooks.phishing_link import PhishingLinkPlaybook
from soar.playbooks.cryptomining import CryptominingPlaybook

logger = logging.getLogger(__name__)

# ── Playbook Registry ──────────────────────────────────────────────────────
# Maps scenario names to playbook classes
_PLAYBOOK_REGISTRY: dict[str, type[BasePlaybook]] = {
    # Brute Force
    "bruteforce":           BruteForcePlaybook,
    "password_spray":       BruteForcePlaybook,
    "credential_access":    BruteForcePlaybook,
    # Ransomware
    "ransomware":           RansomwarePlaybook,
    "data_encryption":      RansomwarePlaybook,
    # Lateral Movement
    "lateral_movement":     LateralMovementPlaybook,
    "credential_theft":     LateralMovementPlaybook,
    # Data Exfiltration
    "data_exfiltration":    DataExfiltrationPlaybook,
    "c2_beaconing":         DataExfiltrationPlaybook,
    "exfiltration":         DataExfiltrationPlaybook,
    # Privilege Escalation
    "privilege_escalation": PrivilegeEscalationPlaybook,
    "new_admin":            PrivilegeEscalationPlaybook,
    "persistence":          PrivilegeEscalationPlaybook,
    # Token Theft
    "token_theft":          TokenTheftPlaybook,
    "session_hijack":       TokenTheftPlaybook,
    "oauth_abuse":          TokenTheftPlaybook,
    # Phishing Link
    "phishing_link":        PhishingLinkPlaybook,
    "inbound_phish":        PhishingLinkPlaybook,
    "malicious_email":      PhishingLinkPlaybook,
    # Cryptomining
    "cryptomining":         CryptominingPlaybook,
    "unauthorized_miner":   CryptominingPlaybook,
    "coinminer":            CryptominingPlaybook,
}

# In-memory execution history (last 100 runs)
_execution_history: list[dict] = []
MAX_HISTORY = 100


class SOARExecutor:
    """Main SOAR engine — selects and runs playbooks."""

    def run(
        self,
        incident_id: int,
        scenario: str,
        context: dict,
        *,
        ws_broadcast=None,  # Optional async callback for WebSocket updates
    ) -> PlaybookResult:
        """
        Execute the appropriate playbook for a given scenario.

        Parameters
        ----------
        incident_id : int
        scenario    : str  — e.g. "bruteforce", "ransomware"
        context     : dict — {"attacker_ip": ..., "target_user": ..., "target_device": ...}
        ws_broadcast: Optional async coroutine to broadcast WS messages

        Returns
        -------
        PlaybookResult
        """
        scenario_key = scenario.lower().replace(" ", "_").replace("-", "_")

        playbook_cls = _PLAYBOOK_REGISTRY.get(scenario_key)
        if playbook_cls is None:
            logger.warning(
                f"[SOAR] No playbook for scenario '{scenario}'. "
                f"Available: {list(_PLAYBOOK_REGISTRY.keys())}"
            )
            # Default to brute force as safe fallback
            playbook_cls = BruteForcePlaybook

        # Inject incident_id into context
        context["incident_id"] = incident_id

        playbook = playbook_cls(incident_id=incident_id, context=context)
        logger.info(f"[SOAR] Selected playbook: {playbook.name}")

        result = playbook.run()

        # Store in history
        history_entry = result.to_dict()
        history_entry["scenario"] = scenario
        _execution_history.append(history_entry)
        if len(_execution_history) > MAX_HISTORY:
            _execution_history.pop(0)

        return result

    def get_history(self, limit: int = 20) -> list[dict]:
        """Return recent playbook execution history."""
        return list(reversed(_execution_history))[:limit]

    def list_playbooks(self) -> list[dict]:
        """Return all available playbook definitions."""
        seen = set()
        playbooks = []
        for scenario, cls in _PLAYBOOK_REGISTRY.items():
            if cls.__name__ not in seen:
                seen.add(cls.__name__)
                # Instantiate temporarily to count steps
                dummy = cls(incident_id=0, context={
                    "attacker_ip": "0.0.0.0",
                    "target_user": "user@corp.local",
                    "target_device": "DEVICE-001",
                })
                steps = dummy.build_steps()
                playbooks.append({
                    "name": cls.name,
                    "description": cls.description,
                    "applicable_scenarios": cls.applicable_scenarios,
                    "step_count": len(steps),
                    "steps": [s.name for s in steps],
                })
        return playbooks


# Global singleton
soar_executor = SOARExecutor()
