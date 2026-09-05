"""
backend/tests/test_simulator.py
--------------------------------
Unit tests for Log Simulator (7 Log Sources, 8 Attack Types).
"""

import pytest
from siem.simulator.simulator import (
    LOG_SOURCES,
    SCENARIOS,
    generate_noise_alert,
    generate_attack_scenario,
    simulate_manual_attack,
    set_alert_callback,
)
from data.schema import Alert


class TestLogSimulator:
    def test_log_sources_count(self):
        assert len(LOG_SOURCES) == 7
        assert "authentication" in LOG_SOURCES
        assert "firewall" in LOG_SOURCES
        assert "edr" in LOG_SOURCES
        assert "dns" in LOG_SOURCES
        assert "cloud_audit" in LOG_SOURCES
        assert "email" in LOG_SOURCES
        assert "proxy" in LOG_SOURCES

    def test_scenarios_count(self):
        assert len(SCENARIOS) == 8
        expected_scenarios = [
            "bruteforce",
            "lateral_movement",
            "ransomware",
            "token_theft",
            "data_exfiltration",
            "privilege_escalation",
            "phishing_link",
            "cryptomining",
        ]
        for s in expected_scenarios:
            assert s in SCENARIOS

    def test_generate_noise_alert(self):
        alert = generate_noise_alert()
        assert isinstance(alert, Alert)
        assert alert.LogSource in LOG_SOURCES
        assert alert.SuspicionLevel >= 0.0

    def test_generate_attack_scenarios(self):
        for scenario_name in SCENARIOS:
            alerts = generate_attack_scenario(scenario_name)
            assert len(alerts) >= 3
            assert all(isinstance(a, Alert) for a in alerts)
            assert all(a.IncidentGrade == "TruePositive" for a in alerts)
            assert all(a.LogSource in LOG_SOURCES for a in alerts)

    def test_simulate_manual_attack_callback(self):
        collected = []
        set_alert_callback(lambda alert: collected.append(alert))

        simulate_manual_attack("ransomware")
        assert len(collected) >= 4
        assert any(a.AlertTitle == "Ransomware File Encryption" for a in collected)

        # Reset callback
        set_alert_callback(None)
