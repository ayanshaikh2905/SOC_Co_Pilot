"""
backend/tests/test_shap.py
---------------------------
Unit tests for SHAP explainability layer.
"""

import pytest
from ml.shap_explainer import explain_prediction, SHAPExplainer
from data.schema import Alert, Incident


@pytest.fixture
def sample_incident():
    a1 = Alert(
        IncidentId=8001,
        AlertTitle="Password Spray Attack",
        Category="CredentialAccess",
        MitreTechniques="T1110",
        SuspicionLevel=0.85,
        IpAddress="185.220.101.5",
        DeviceName="WKSTN-001",
        AccountUpn="admin@corp.local",
        CountryCode="RU",
        IncidentGrade="TruePositive",
        LogSource="authentication",
    )
    a2 = Alert(
        IncidentId=8001,
        AlertTitle="Valid Account Login",
        Category="InitialAccess",
        MitreTechniques="T1078",
        SuspicionLevel=0.75,
        IpAddress="185.220.101.5",
        DeviceName="WKSTN-002",
        AccountUpn="admin@corp.local",
        CountryCode="RU",
        IncidentGrade="TruePositive",
        LogSource="authentication",
    )
    inc = Incident(
        IncidentId=8001,
        IncidentGrade="TruePositive",
        alerts=[a1, a2],
        unique_ips=["185.220.101.5"],
        unique_devices=["WKSTN-001", "WKSTN-002"],
        unique_accounts=["admin@corp.local"],
        unique_countries=["RU"],
        categories=["CredentialAccess", "InitialAccess"],
        mitre_techniques=["T1110", "T1078"],
        max_suspicion=0.85,
        alert_count=2,
    )
    return inc


class TestSHAPExplainer:
    def test_explain_prediction_structure(self, sample_incident):
        res = explain_prediction(sample_incident, prediction="TruePositive", confidence=0.92)
        assert isinstance(res, dict)
        assert res["prediction"] == "TruePositive"
        assert res["confidence"] == 0.92
        assert "shap_values" in res
        assert "top_features" in res
        assert "reasoning" in res
        assert isinstance(res["reasoning"], str)
        assert len(res["reasoning"]) > 10

    def test_top_features_format(self, sample_incident):
        res = explain_prediction(sample_incident, prediction="TruePositive", confidence=0.88)
        top = res["top_features"]
        assert isinstance(top, list)
        if top:
            item = top[0]
            assert "feature" in item
            assert "shap_value" in item
            assert "direction" in item
            assert item["direction"] in ["increases_risk", "decreases_risk"]

    def test_explainer_singleton(self):
        explainer = SHAPExplainer()
        assert explainer is not None
