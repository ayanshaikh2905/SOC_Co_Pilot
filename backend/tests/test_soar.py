"""
backend/tests/test_soar.py
---------------------------
Unit tests for SOAR Engine, Playbooks, and Action Execution.
"""

import pytest
from soar.executor import soar_executor, SOARExecutor
from soar.actions.executor import execute_action, list_actions
from soar.playbooks.base import StepStatus
from soar.playbooks.bruteforce import BruteForcePlaybook
from soar.playbooks.ransomware import RansomwarePlaybook
from soar.playbooks.lateral_movement import LateralMovementPlaybook
from soar.playbooks.data_exfiltration import DataExfiltrationPlaybook
from soar.playbooks.privilege_escalation import PrivilegeEscalationPlaybook
from soar.playbooks.token_theft import TokenTheftPlaybook
from soar.playbooks.phishing_link import PhishingLinkPlaybook
from soar.playbooks.cryptomining import CryptominingPlaybook


class TestSOARActions:
    def test_list_actions(self):
        actions = list_actions()
        assert "block_ip" in actions
        assert "disable_user" in actions
        assert "isolate_device" in actions
        assert "revoke_token" in actions

    def test_execute_block_ip(self):
        result = execute_action("block_ip", {"ip": "1.2.3.4"}, {})
        assert "1.2.3.4" in result
        assert "blocked" in result.lower()

    def test_execute_unknown_action_raises(self):
        with pytest.raises(ValueError):
            execute_action("non_existent_action", {}, {})


class TestSOARPlaybooks:
    def test_bruteforce_playbook_execution(self):
        pb = BruteForcePlaybook(incident_id=101, context={"attacker_ip": "192.168.1.50", "target_user": "admin@corp.local"})
        result = pb.run()
        assert result.status == "completed"
        assert len(result.steps) == 7
        assert all(s.status == StepStatus.SUCCESS for s in result.steps)

    def test_token_theft_playbook(self):
        pb = TokenTheftPlaybook(incident_id=102, context={"attacker_ip": "185.220.101.5", "target_user": "victim@corp.local"})
        result = pb.run()
        assert result.status == "completed"
        assert any(s.action == "revoke_token" for s in result.steps)

    def test_phishing_link_playbook(self):
        pb = PhishingLinkPlaybook(incident_id=103, context={"attacker_ip": "104.21.5.5", "target_user": "user@corp.local", "target_device": "WKSTN-001"})
        result = pb.run()
        assert result.status == "completed"
        assert any(s.action == "quarantine_email" for s in result.steps)

    def test_cryptomining_playbook(self):
        pb = CryptominingPlaybook(incident_id=104, context={"attacker_ip": "91.66.1.1", "target_user": "user@corp.local", "target_device": "WKSTN-002"})
        result = pb.run()
        assert result.status == "completed"
        assert any(s.action == "take_snapshot" for s in result.steps)


class TestSOARExecutor:
    def test_executor_run_and_history(self):
        executor = SOARExecutor()
        result = executor.run(
            incident_id=999,
            scenario="bruteforce",
            context={"attacker_ip": "10.0.0.1", "target_user": "test@corp.local"}
        )
        assert result.status == "completed"
        history = executor.get_history(limit=5)
        assert len(history) >= 1
        assert history[0]["incident_id"] == 999

    def test_list_playbooks(self):
        executor = SOARExecutor()
        playbooks = executor.list_playbooks()
        assert len(playbooks) >= 8
        playbook_names = [p["name"] for p in playbooks]
        assert "token_theft_response" in playbook_names
        assert "phishing_link_response" in playbook_names
        assert "cryptomining_response" in playbook_names
