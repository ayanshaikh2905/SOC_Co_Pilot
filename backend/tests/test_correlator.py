"""
tests/test_correlator.py
------------------------
Unit tests for engine/correlator.py.
"""

import pytest
from data.schema import Alert
from engine.correlator import correlate_alerts


def make_alert(**kwargs) -> Alert:
    defaults = dict(
        IncidentId=1,
        AlertTitle="Test Alert",
        Category="Malware",
        MitreTechniques="T1078",
        SuspicionLevel=0.5,
        IpAddress="1.2.3.4",
        DeviceName="WKSTN-001",
        AccountUpn="user@corp.local",
        CountryCode="US",
        IncidentGrade="TruePositive",
    )
    defaults.update(kwargs)
    return Alert(**defaults)


class TestCorrelator:

    def test_single_incident_grouping(self):
        """Two alerts with the same IncidentId should form one incident."""
        alerts = [make_alert(IncidentId=10), make_alert(IncidentId=10)]
        incidents = correlate_alerts(alerts)
        assert len(incidents) == 1
        assert incidents[0].IncidentId == 10
        assert incidents[0].alert_count == 2

    def test_multiple_incidents(self):
        """Alerts with different IncidentIds should form separate incidents."""
        alerts = [
            make_alert(IncidentId=1),
            make_alert(IncidentId=2),
            make_alert(IncidentId=1),
        ]
        incidents = correlate_alerts(alerts)
        assert len(incidents) == 2
        ids = [i.IncidentId for i in incidents]
        assert 1 in ids and 2 in ids

    def test_unique_ips_deduplication(self):
        """Same IP from two alerts should appear only once in unique_ips."""
        alerts = [
            make_alert(IpAddress="10.0.0.1"),
            make_alert(IpAddress="10.0.0.1"),
            make_alert(IpAddress="10.0.0.2"),
        ]
        incidents = correlate_alerts(alerts)
        assert sorted(incidents[0].unique_ips) == ["10.0.0.1", "10.0.0.2"]

    def test_max_suspicion(self):
        """max_suspicion should be the max across all alerts."""
        alerts = [
            make_alert(SuspicionLevel=0.3),
            make_alert(SuspicionLevel=0.9),
            make_alert(SuspicionLevel=0.5),
        ]
        incidents = correlate_alerts(alerts)
        assert incidents[0].max_suspicion == pytest.approx(0.9)

    def test_mitre_techniques_collected(self):
        """All unique MITRE techniques should be collected."""
        alerts = [
            make_alert(MitreTechniques="T1078,T1059"),
            make_alert(MitreTechniques="T1059,T1566"),
        ]
        incidents = correlate_alerts(alerts)
        techs = set(incidents[0].mitre_techniques)
        assert techs == {"T1078", "T1059", "T1566"}

    def test_empty_input(self):
        """Empty alert list should return empty incident list."""
        assert correlate_alerts([]) == []

    def test_incident_grade_taken_from_first_alert(self):
        """IncidentGrade should be the first non-Unknown grade encountered."""
        alerts = [make_alert(IncidentGrade="TruePositive"), make_alert(IncidentGrade="TruePositive")]
        incidents = correlate_alerts(alerts)
        assert incidents[0].IncidentGrade == "TruePositive"

    def test_countries_deduplication(self):
        """Duplicate countries across alerts should be deduplicated."""
        alerts = [
            make_alert(CountryCode="US"),
            make_alert(CountryCode="US"),
            make_alert(CountryCode="RU"),
        ]
        incidents = correlate_alerts(alerts)
        assert set(incidents[0].unique_countries) == {"US", "RU"}
