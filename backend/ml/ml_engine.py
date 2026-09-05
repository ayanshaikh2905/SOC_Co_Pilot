import os
import joblib
import pandas as pd
import numpy as np
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# From our data schema
from data.schema import Incident, Alert

logger = logging.getLogger(__name__)

# Constants
MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "soc_model.pkl")
FEATURES_PATH = os.path.join(os.path.dirname(__file__), "models", "feature_names.pkl")

class MLEngine:
    def __init__(self):
        self.model = None
        self.feature_names = None
        self.is_loaded = False
        self._feature_template = None # For optimization

    def _load_model(self):
        if self.is_loaded:
            return

        try:
            if os.path.exists(MODEL_PATH) and os.path.exists(FEATURES_PATH):
                from xgboost import XGBClassifier # Ensure XGBoost is available
                self.model = joblib.load(MODEL_PATH)
                self.feature_names = joblib.load(FEATURES_PATH)
                
                # Pre-map feature names to indices for NumPy optimization
                self._feat_to_idx = {feat: i for i, feat in enumerate(self.feature_names)}
                self._num_features = len(self.feature_names)
                
                self.is_loaded = True
                logger.info(f"[+] ML Model loaded ({self._num_features} features).")
            else:
                logger.warning(f"ML Model files not found at {MODEL_PATH}")
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")

    def predict(self, incident: Incident) -> Tuple[str, float]:
        """
        Predict the IncidentGrade and confidence for a given Incident.
        """
        if not self.is_loaded:
            self._load_model()
            if not self.is_loaded:
                return "Unknown", 0.0

        try:
            # 1. Prepare data for the representative alert (usually the most suspicious one)
            # Find the alert with max suspicion or just the first one if all same
            rep_alert = max(incident.alerts, key=lambda a: a.SuspicionLevel) if incident.alerts else None
            if not rep_alert:
                return "Unknown", 0.0

            # 2. Extract base features
            now = datetime.now()
            data = {
                "Id": rep_alert.IncidentId, # Use IncidentId as a proxy for Id if not available
                "OrgId": 0,
                "IncidentId": incident.IncidentId,
                "AlertId": 0,
                "DetectorId": 0,
                "AlertTitle": 1, # Simplified frequency encoding
                "DeviceId": 0,
                "Sha256": 0,
                "IpAddress": 1,
                "Url": 0,
                "AccountSid": 0,
                "AccountUpn": 0,
                "AccountObjectId": 0,
                "AccountName": 1,
                "DeviceName": 1,
                "NetworkMessageId": 0,
                "RegistryKey": 0,
                "RegistryValueName": 0,
                "RegistryValueData": 0,
                "ApplicationId": 0,
                "ApplicationName": 0,
                "OAuthApplicationId": 0,
                "FileName": 1,
                "FolderPath": 0,
                "ResourceIdName": 0,
                "OSFamily": 5, # Windows
                "OSVersion": 66, # Default
                "CountryCode": 242, # US
                "State": 1445,
                "City": 10630,
                "AlertsPerDevice": len(incident.alerts),
                "AlertsPerUser": len(incident.alerts),
                "AlertsPerIP": len(incident.alerts),
                "Hour": now.hour,
                "Day": now.day,
                "Month": now.month
            }

            # 3. Handle features using NumPy array
            arr = np.zeros((1, self._num_features), dtype=np.float32)
            
            # Fill base features
            for k, v in data.items():
                if k in self._feat_to_idx:
                    arr[0, self._feat_to_idx[k]] = v
            
            # Set active categories/techniques
            cat_feat = f"Category_{rep_alert.Category}"
            if cat_feat in self._feat_to_idx:
                arr[0, self._feat_to_idx[cat_feat]] = 1

            if rep_alert.MitreTechniques:
                mitre_feat = f"MitreTechniques_{rep_alert.MitreTechniques}"
                if mitre_feat in self._feat_to_idx:
                    arr[0, self._feat_to_idx[mitre_feat]] = 1
                else:
                    for tech in rep_alert.MitreTechniques.split(";"):
                        tech_feat = f"MitreTechniques_{tech.strip()}"
                        if tech_feat in self._feat_to_idx:
                            arr[0, self._feat_to_idx[tech_feat]] = 1

            # 5. Predict using raw array (much faster than DataFrame)
            probs = self.model.predict_proba(arr)[0]
            pred_idx = np.argmax(probs)
            confidence = float(probs[pred_idx])

            # Class mapping (from notebook: 0: BenignPositive, 1: FalsePositive, 2: TruePositive)
            grade_map = {0: "BenignPositive", 1: "FalsePositive", 2: "TruePositive"}
            predicted_grade = grade_map.get(pred_idx, "Unknown")

            logger.info(f"ML Prediction for Incident {incident.IncidentId}: {predicted_grade} ({confidence:.2f})")
            return predicted_grade, confidence

        except Exception as e:
            logger.error(f"Error during ML inference: {e}")
            return "Unknown", 0.0

# Singleton instance (lazy loaded)
engine = MLEngine()

def predict_incident_grade(incident: Incident) -> Tuple[str, float]:
    return engine.predict(incident)
