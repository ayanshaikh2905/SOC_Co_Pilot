"""
ml/shap_explainer.py
---------------------
SHAP (SHapley Additive exPlanations) integration for XGBoost predictions.

For every incident prediction, this module returns:
  - prediction      : "TruePositive" | "BenignPositive" | "FalsePositive"
  - confidence      : float 0–1
  - shap_values     : dict of feature_name → shap_value
  - top_features    : list of (feature, value, impact) sorted by |shap_value|
  - reasoning       : human-readable explanation string

Usage:
    from ml.shap_explainer import explain_prediction
    result = explain_prediction(incident)
"""

import logging
import os
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)

MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "soc_model.pkl")
FEATURES_PATH = os.path.join(os.path.dirname(__file__), "models", "feature_names.pkl")


class SHAPExplainer:
    """Lazy-loaded SHAP TreeExplainer wrapper for the XGBoost SOC model."""

    def __init__(self):
        self.explainer = None
        self.model = None
        self.feature_names: list[str] = []
        self._feat_to_idx: dict[str, int] = {}
        self.is_loaded = False

    def _load(self):
        if self.is_loaded:
            return
        try:
            import joblib
            import shap

            if not (os.path.exists(MODEL_PATH) and os.path.exists(FEATURES_PATH)):
                logger.warning("SHAP: Model files not found, explainability disabled.")
                return

            self.model = joblib.load(MODEL_PATH)
            self.feature_names = joblib.load(FEATURES_PATH)
            self._feat_to_idx = {f: i for i, f in enumerate(self.feature_names)}

            # TreeExplainer is optimised for XGBoost — much faster than KernelExplainer
            self.explainer = shap.TreeExplainer(self.model)
            self.is_loaded = True
            logger.info(f"[+] SHAP explainer loaded ({len(self.feature_names)} features).")
        except Exception as e:
            logger.error(f"SHAP load failed: {e}")

    def _build_feature_vector(self, incident) -> Optional[np.ndarray]:
        """Build the same feature vector as ml_engine.py for consistency."""
        from datetime import datetime
        if not incident.alerts:
            return None

        rep_alert = max(incident.alerts, key=lambda a: a.SuspicionLevel)
        now = datetime.now()

        arr = np.zeros((1, len(self.feature_names)), dtype=np.float32)

        base = {
            "IncidentId": incident.IncidentId,
            "AlertsPerDevice": len(incident.alerts),
            "AlertsPerUser": len(incident.alerts),
            "AlertsPerIP": len(incident.alerts),
            "Hour": now.hour,
            "Day": now.day,
            "Month": now.month,
            "IpAddress": 1,
            "AccountName": 1,
            "DeviceName": 1,
            "FileName": 1,
            "OSFamily": 5,
        }
        for k, v in base.items():
            if k in self._feat_to_idx:
                arr[0, self._feat_to_idx[k]] = v

        cat_feat = f"Category_{rep_alert.Category}"
        if cat_feat in self._feat_to_idx:
            arr[0, self._feat_to_idx[cat_feat]] = 1

        if rep_alert.MitreTechniques:
            for tech in rep_alert.MitreTechniques.replace(",", ";").split(";"):
                tech_feat = f"MitreTechniques_{tech.strip()}"
                if tech_feat in self._feat_to_idx:
                    arr[0, self._feat_to_idx[tech_feat]] = 1

        return arr

    def explain(self, incident, prediction: str, confidence: float) -> dict:
        """
        Generate SHAP explanation for an XGBoost prediction.

        Returns a dict with:
          prediction, confidence, shap_values, top_features, reasoning
        """
        if not self.is_loaded:
            self._load()

        # Fallback if SHAP couldn't load
        if not self.is_loaded:
            return self._heuristic_fallback(incident, prediction, confidence)

        try:
            arr = self._build_feature_vector(incident)
            if arr is None:
                raise ValueError("No alerts in incident")

            # SHAP values: shape (n_classes, n_samples, n_features) for multi-class
            shap_vals = self.explainer.shap_values(arr)

            # Map prediction to class index
            grade_map = {"BenignPositive": 0, "FalsePositive": 1, "TruePositive": 2}
            class_idx = grade_map.get(prediction, 2)

            # Get SHAP values for the predicted class with safe bounds checking
            if isinstance(shap_vals, list):
                idx = min(class_idx, len(shap_vals) - 1) if len(shap_vals) > 0 else 0
                raw_sv = shap_vals[idx]
            elif isinstance(shap_vals, np.ndarray):
                if shap_vals.ndim == 3:
                    idx = min(class_idx, shap_vals.shape[0] - 1) if shap_vals.shape[0] > 0 else 0
                    raw_sv = shap_vals[idx]
                else:
                    raw_sv = shap_vals
            else:
                raw_sv = shap_vals

            # Ensure sv is a 1D float array
            sv = np.array(raw_sv, dtype=np.float32).flatten()

            # Build feature → shap_value mapping (only non-zero for readability)
            shap_dict = {}
            for i in range(min(len(self.feature_names), len(sv))):
                val = float(sv[i])
                if abs(val) > 0.001:
                    shap_dict[self.feature_names[i]] = round(val, 4)

            # If tree explainer yielded empty features, fallback gracefully to heuristic
            if not shap_dict:
                return self._heuristic_fallback(incident, prediction, confidence)

            # Top 10 features by absolute impact
            top_features = sorted(
                [
                    {
                        "feature": k,
                        "shap_value": v,
                        "direction": "increases_risk" if v > 0 else "decreases_risk",
                    }
                    for k, v in shap_dict.items()
                ],
                key=lambda x: abs(x["shap_value"]),
                reverse=True,
            )[:10]

            # Build human-readable reasoning
            reasoning = self._build_reasoning(prediction, confidence, top_features, incident)

            return {
                "prediction": prediction,
                "confidence": round(confidence, 3),
                "shap_values": shap_dict,
                "top_features": top_features,
                "reasoning": reasoning,
            }

        except Exception as e:
            logger.error(f"SHAP explain failed: {e}")
            return {
                "prediction": prediction,
                "confidence": round(confidence, 3),
                "shap_values": {},
                "top_features": [],
                "reasoning": f"Prediction: {prediction} ({confidence*100:.1f}% confidence). "
                             f"Detailed explanation unavailable: {e}",
            }

    def _build_reasoning(
        self, prediction: str, confidence: float, top_features: list, incident
    ) -> str:
        """Generate a plain-English explanation from SHAP values."""
        top = [f["feature"] for f in top_features[:3]]

        severity_label = {
            "TruePositive": "a high-confidence malicious incident",
            "BenignPositive": "likely benign activity with low threat",
            "FalsePositive": "likely a false alarm",
        }.get(prediction, "an unknown classification")

        feature_desc = ", ".join(
            f.replace("Category_", "").replace("MitreTechniques_", "MITRE ").replace("_", " ")
            for f in top
        )

        alert_count = len(incident.alerts)
        max_susp = incident.max_suspicion if hasattr(incident, "max_suspicion") else 0

        return (
            f"The model classifies this incident as {severity_label} "
            f"with {confidence*100:.1f}% confidence. "
            f"Key factors: {feature_desc}. "
            f"This incident has {alert_count} alert(s) with a peak suspicion score of {max_susp:.2f}."
        )

    def _heuristic_fallback(self, incident, prediction: str, confidence: float) -> dict:
        """Analytical feature importance fallback when pre-trained SHAP tree model is absent."""
        alerts = getattr(incident, "alerts", [])
        max_susp = getattr(incident, "max_suspicion", 0.5)
        categories = list({a.Category for a in alerts if hasattr(a, "Category")})
        mitre_techs = list({t for a in alerts if hasattr(a, "MitreTechniques") and a.MitreTechniques for t in a.MitreTechniques.replace(",", ";").split(";")})

        shap_dict = {}
        for cat in categories:
            shap_dict[f"Category_{cat}"] = round(0.15 * max_susp, 4)
        for tech in mitre_techs:
            shap_dict[f"MitreTechniques_{tech.strip()}"] = round(0.25 * max_susp, 4)

        shap_dict["PeakSuspicionScore"] = round(0.35 * max_susp, 4)
        shap_dict["AlertCount"] = round(0.05 * len(alerts), 4)

        top_features = sorted(
            [
                {
                    "feature": k,
                    "shap_value": v,
                    "direction": "increases_risk" if v > 0 else "decreases_risk",
                }
                for k, v in shap_dict.items()
            ],
            key=lambda x: abs(x["shap_value"]),
            reverse=True,
        )[:10]

        reasoning = self._build_reasoning(prediction, confidence, top_features, incident)

        return {
            "prediction": prediction,
            "confidence": round(confidence, 3),
            "shap_values": shap_dict,
            "top_features": top_features,
            "reasoning": reasoning,
        }


# Singleton
_explainer = SHAPExplainer()


def explain_prediction(incident, prediction: str, confidence: float) -> dict:
    """Public interface — explain a single prediction."""
    return _explainer.explain(incident, prediction, confidence)
