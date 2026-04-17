import sys
import os

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data.schema import Alert, Incident
from engine.ml_engine import predict_incident_grade

def test_ml_prediction():
    # Create a dummy alert
    alert = Alert(
        IncidentId=123,
        AlertTitle="Suspicious Sign-in Activity",
        Category="InitialAccess",
        MitreTechniques="T1078",
        SuspicionLevel=0.8,
        IpAddress="1.2.3.4",
        DeviceName="WKSTN-0001",
        AccountUpn="user@corp.local",
        CountryCode="US"
    )
    
    # Create a dummy incident
    incident = Incident(
        IncidentId=123,
        IncidentGrade="Unknown",
        alerts=[alert],
        unique_ips=["1.2.3.4"],
        unique_devices=["WKSTN-0001"],
        unique_accounts=["user@corp.local"],
        unique_countries=["US"],
        categories=["InitialAccess"],
        mitre_techniques=["T1078"],
        max_suspicion=0.8,
        alert_count=1
    )
    
    print(f"Running ML prediction for Incident {incident.IncidentId}...")
    grade, confidence = predict_incident_grade(incident)
    
    print(f"Result: {grade} (Confidence: {confidence:.2f})")
    
    assert grade in ["TruePositive", "BenignPositive", "FalsePositive", "Unknown"]
    print("✅ Test passed!")

if __name__ == "__main__":
    test_ml_prediction()
