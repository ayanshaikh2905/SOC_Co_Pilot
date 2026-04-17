"""
tests/test_api.py
-----------------
Integration tests for the FastAPI endpoints using TestClient.
The pipeline is loaded with fully synthetic data (no CSV needed).
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch

# ── We patch api.state.load_pipeline so tests don't need the CSV ──────────
from data.schema import Alert, Incident, FlaggedIncident, DetectionFlag


def _make_synthetic_fi():
    """Build two FlaggedIncidents for use in tests."""
    alert1 = Alert(
        IncidentId=99001,
        AlertTitle="Password Spray Attack",
        Category="CredentialAccess",
        MitreTechniques="T1110",
        SuspicionLevel=0.9,
        IpAddress="185.0.0.1",
        DeviceName="WKSTN-001",
        AccountUpn="admin@corp.local",
        CountryCode="RU",
        IncidentGrade="TruePositive",
    )
    alert2 = Alert(
        IncidentId=99001,
        AlertTitle="Suspicious Sign-in",
        Category="InitialAccess",
        MitreTechniques="T1078",
        SuspicionLevel=0.85,
        IpAddress="185.0.0.2",
        DeviceName="WKSTN-002",
        AccountUpn="admin@corp.local",
        CountryCode="CN",
        IncidentGrade="TruePositive",
    )
    inc1 = Incident(
        IncidentId=99001,
        IncidentGrade="TruePositive",
        alerts=[alert1, alert2],
        unique_ips=["185.0.0.1", "185.0.0.2"],
        unique_devices=["WKSTN-001", "WKSTN-002"],
        unique_accounts=["admin@corp.local"],
        unique_countries=["CN", "RU"],
        categories=["CredentialAccess", "InitialAccess"],
        mitre_techniques=["T1078", "T1110"],
        max_suspicion=0.9,
        alert_count=2,
    )
    fi1 = FlaggedIncident(
        incident=inc1,
        flags=[
            DetectionFlag(
                rule_name="HIGH_SUSPICION",
                severity="CRITICAL",
                description="Sus score 0.9",
            ),
            DetectionFlag(
                rule_name="GEO_ANOMALY",
                severity="MEDIUM",
                description="RU and CN",
            ),
        ],
    )

    inc2 = Incident(
        IncidentId=99002,
        IncidentGrade="BenignPositive",
        alerts=[],
        unique_ips=["10.0.0.1"],
        unique_devices=["WKSTN-010"],
        unique_accounts=["user@corp.local"],
        unique_countries=["US"],
        categories=["Benign"],
        mitre_techniques=[],
        max_suspicion=0.2,
        alert_count=1,
    )
    fi2 = FlaggedIncident(incident=inc2, flags=[])

    return [fi1, fi2]


@pytest.fixture(scope="module")
def client():
    """Create a TestClient with the pipeline mocked out."""
    synthetic_fi = _make_synthetic_fi()
    fi_dict = {fi.incident.IncidentId: fi for fi in synthetic_fi}
    with patch("api.state._flagged_incidents_by_id", fi_dict):
        from api.main import app
        
        # Override the lifespan so it doesn't run load_pipeline() and wipe our mock
        from contextlib import asynccontextmanager
        @asynccontextmanager
        async def mock_lifespan(app):
            yield
            
        app.router.lifespan_context = mock_lifespan
        
        with TestClient(app, raise_server_exceptions=True) as c:
            yield c


class TestHealthAndStats:

    def test_health(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

    def test_stats(self, client):
        r = client.get("/stats")
        assert r.status_code == 200
        data = r.json()
        assert "total_incidents" in data
        assert data["total_incidents"] == 2


class TestIncidentsEndpoints:

    def test_list_incidents_200(self, client):
        r = client.get("/incidents")
        assert r.status_code == 200
        body = r.json()
        assert "incidents" in body
        assert body["meta"]["total"] == 2

    def test_list_incidents_flagged_only(self, client):
        r = client.get("/incidents?flagged_only=true")
        assert r.status_code == 200
        body = r.json()
        assert body["meta"]["total"] == 1
        assert body["incidents"][0]["IncidentId"] == 99001

    def test_list_incidents_grade_filter(self, client):
        r = client.get("/incidents?grade=BenignPositive")
        assert r.status_code == 200
        body = r.json()
        assert body["meta"]["total"] == 1
        assert body["incidents"][0]["IncidentId"] == 99002

    def test_get_incident_detail_200(self, client):
        r = client.get("/incidents/99001")
        assert r.status_code == 200
        body = r.json()
        assert body["IncidentId"] == 99001
        assert len(body["flags"]) == 2
        assert len(body["alerts"]) == 2

    def test_get_incident_not_found_404(self, client):
        r = client.get("/incidents/99999")
        assert r.status_code == 404

    def test_get_incident_detail_has_mitre(self, client):
        r = client.get("/incidents/99001")
        body = r.json()
        assert "T1110" in body["mitre_techniques"]


class TestAlertsEndpoint:

    def test_list_alerts_200(self, client):
        r = client.get("/alerts")
        assert r.status_code == 200
        body = r.json()
        assert "alerts" in body
        # 2 alerts from incident 99001, 0 from 99002 (empty alerts list)
        assert body["meta"]["total"] == 2

    def test_filter_alerts_by_incident(self, client):
        r = client.get("/alerts?incident_id=99001")
        assert r.status_code == 200
        body = r.json()
        assert all(a["IncidentId"] == 99001 for a in body["alerts"])
