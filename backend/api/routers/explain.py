"""
api/routers/explain.py
-----------------------
SHAP Explainability endpoint.

Routes:
  GET /explain/{incident_id}   — Return SHAP explanation for an incident's ML prediction
"""

import logging
from fastapi import APIRouter, HTTPException

from api.state import get_flagged_incident_by_id
from ml.ml_engine import predict_incident_grade
from ml.shap_explainer import explain_prediction

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/explain", tags=["Explainability"])


@router.get("/{incident_id}", summary="SHAP explanation for ML prediction")
def get_explanation(incident_id: int):
    """
    Return a full SHAP-based explanation for the XGBoost prediction on an incident.

    Response includes:
      - prediction      : Predicted grade (TruePositive / BenignPositive / FalsePositive)
      - confidence      : Model confidence (0–1)
      - shap_values     : Feature name → SHAP value mapping
      - top_features    : Top 10 most influential features
      - reasoning       : Human-readable plain-English explanation
    """
    fi = get_flagged_incident_by_id(incident_id)
    if fi is None:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")

    prediction, confidence = predict_incident_grade(fi.incident)
    result = explain_prediction(fi.incident, prediction, confidence)

    return result
