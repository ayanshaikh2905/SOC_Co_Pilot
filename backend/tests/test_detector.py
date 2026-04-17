"""
tests/test_detector.py
----------------------
Unit tests for engine/detector.py.

Each test verifies that a specific rule fires (or doesn't fire) on
synthetic Incident objects designed to trigger exactly that rule.
"""

import pytest
from data.schema import Alert, Incident, FlaggedIncident
from engine.detector import detect, _rule_high_suspicion, _rule_multi_ip, \
    _rule_cross_device_account, _rule_geo_anomaly, _rule_high_risk_mitre


def make_incident(**kwargs) -> Incident:
    defaults = dict(
        IncidentId=1,
        IncidentGrade="TruePositive",
        alerts=[],
        unique_ips=[],
        unique_devices=[],
        unique_accounts=[],
        unique_countries=[],
        categories=[],
        mitre_techniques=[],
        max_suspicion=0.5,
        alert_count=2,
    )
    defaults.update(kwargs)
    return Incident(**defaults)


def make_alert(account="user@corp.local", device="WKSTN-001", **kwargs) -> Alert:
    defaults = dict(
        IncidentId=1,
        AlertTitle="Test",
        Category="Malware",
        MitreTechniques=None,
        SuspicionLevel=0.5,
        IpAddress="1.2.3.4",
        DeviceName=device,
        AccountUpn=account,
        CountryCode="US",
        IncidentGrade="TruePositive",
    )
    defaults.update(kwargs)
    return Alert(**defaults)


class TestHighSuspicion:

    def test_fires_above_threshold(self):
        inc = make_incident(max_suspicion=0.85)
        flag = _rule_high_suspicion(inc)
        assert flag is not None
        assert flag.rule_name == "HIGH_SUSPICION"
        assert flag.severity == "CRITICAL"

    def test_does_not_fire_below_threshold(self):
        inc = make_incident(max_suspicion=0.3)
        assert _rule_high_suspicion(inc) is None

    def test_fires_exactly_at_threshold(self):
        inc = make_incident(max_suspicion=0.7)
        assert _rule_high_suspicion(inc) is not None


class TestMultiIP:

    def test_fires_with_three_or_more_ips(self):
        inc = make_incident(unique_ips=["1.1.1.1", "2.2.2.2", "3.3.3.3"])
        flag = _rule_multi_ip(inc)
        assert flag is not None
        assert flag.rule_name == "MULTI_IP"
        assert flag.severity == "HIGH"

    def test_does_not_fire_with_two_ips(self):
        inc = make_incident(unique_ips=["1.1.1.1", "2.2.2.2"])
        assert _rule_multi_ip(inc) is None

    def test_does_not_fire_with_empty_ips(self):
        inc = make_incident(unique_ips=[])
        assert _rule_multi_ip(inc) is None


class TestCrossDeviceAccount:

    def test_fires_when_account_on_multiple_devices(self):
        inc = make_incident(alerts=[
            make_alert(account="bob@corp.local", device="WKSTN-001"),
            make_alert(account="bob@corp.local", device="WKSTN-002"),
        ])
        flag = _rule_cross_device_account(inc)
        assert flag is not None
        assert flag.rule_name == "CROSS_DEVICE_ACCOUNT"
        assert flag.severity == "HIGH"

    def test_does_not_fire_when_account_on_one_device(self):
        inc = make_incident(alerts=[
            make_alert(account="bob@corp.local", device="WKSTN-001"),
            make_alert(account="bob@corp.local", device="WKSTN-001"),
        ])
        assert _rule_cross_device_account(inc) is None

    def test_does_not_fire_different_accounts_different_devices(self):
        inc = make_incident(alerts=[
            make_alert(account="alice@corp.local", device="WKSTN-001"),
            make_alert(account="bob@corp.local", device="WKSTN-002"),
        ])
        # Each account only on one device → no flag
        assert _rule_cross_device_account(inc) is None


class TestGeoAnomaly:

    def test_fires_with_two_countries(self):
        inc = make_incident(unique_countries=["US", "RU"])
        flag = _rule_geo_anomaly(inc)
        assert flag is not None
        assert flag.rule_name == "GEO_ANOMALY"
        assert flag.severity == "MEDIUM"

    def test_does_not_fire_with_one_country(self):
        inc = make_incident(unique_countries=["US"])
        assert _rule_geo_anomaly(inc) is None

    def test_does_not_fire_with_no_country(self):
        inc = make_incident(unique_countries=[])
        assert _rule_geo_anomaly(inc) is None


class TestHighRiskMitre:

    def test_fires_for_known_high_risk_technique(self):
        inc = make_incident(mitre_techniques=["T1078", "T1021"])
        flag = _rule_high_risk_mitre(inc)
        assert flag is not None
        assert flag.rule_name == "HIGH_RISK_MITRE"
        assert "T1078" in flag.description

    def test_does_not_fire_for_non_high_risk_technique(self):
        inc = make_incident(mitre_techniques=["T1021"])  # T1021 not in high-risk set
        assert _rule_high_risk_mitre(inc) is None

    def test_does_not_fire_with_no_techniques(self):
        inc = make_incident(mitre_techniques=[])
        assert _rule_high_risk_mitre(inc) is None


class TestDetect:

    def test_detect_returns_flagged_incidents(self):
        incidents = [
            make_incident(IncidentId=1, max_suspicion=0.9),  # should trigger HIGH_SUSPICION
            make_incident(IncidentId=2, max_suspicion=0.1),  # should not trigger
        ]
        results = detect(incidents)
        assert len(results) == 2
        flagged_ids = [r.incident.IncidentId for r in results if r.flags]
        assert 1 in flagged_ids
        assert 2 not in flagged_ids

    def test_detect_sorts_most_flagged_first(self):
        """Incidents with more flags should appear first."""
        heavily_flagged = make_incident(
            IncidentId=100,
            max_suspicion=0.9,
            unique_ips=["1.1.1.1", "2.2.2.2", "3.3.3.3"],
            unique_countries=["US", "RU"],
            mitre_techniques=["T1078"],
        )
        lightly_flagged = make_incident(IncidentId=200, max_suspicion=0.1)
        results = detect([lightly_flagged, heavily_flagged])
        assert results[0].incident.IncidentId == 100
