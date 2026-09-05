"""
agents/incident_manager.py
---------------------------
Incident Manager Agent

Responsibilities:
  - Entry point of the LangGraph pipeline
  - Load and validate incident data from API state
  - Enrich with ML prediction (SHAP)
  - Set up the AgentState for downstream agents

Reads:  incident_id
Writes: state.incident_data, state.ml_explanation
"""

import logging
from agents.base import AgentState, AgentStatus

logger = logging.getLogger(__name__)


def run(state: AgentState) -> AgentState:
    """LangGraph node: Incident Manager — initialization + ML explanation."""
    state.mark_agent("incident_manager", AgentStatus.RUNNING)
    logger.info(f"[IM Agent] Initializing pipeline for incident {state.incident_id}")

    try:
        # Load incident from global state if not already populated
        from api.state import get_flagged_incident_by_id
        fi = get_flagged_incident_by_id(state.incident_id)

        if fi is not None:
            state.incident_data = fi.model_dump()
        elif not state.incident_data:
            raise ValueError(f"Incident {state.incident_id} not found in pipeline state")

        # Get ML prediction + SHAP explanation
        if fi is not None:
            try:
                from ml.ml_engine import predict_incident_grade
                from ml.shap_explainer import explain_prediction
                prediction, confidence = predict_incident_grade(fi.incident)
                state.ml_explanation = explain_prediction(fi.incident, prediction, confidence)
                logger.info(f"[IM Agent] ML prediction: {prediction} ({confidence:.1%})")
            except Exception as ml_err:
                logger.warning(f"[IM Agent] ML explanation failed (non-fatal): {ml_err}")
                state.ml_explanation = {}

            logger.info(
                f"[IM Agent] Loaded incident {state.incident_id}: "
                f"{len(fi.incident.alerts)} alerts, grade={fi.incident.IncidentGrade}"
            )
        else:
            logger.info(f"[IM Agent] Initialized from dict state for incident {state.incident_id}")

        state.mark_agent("incident_manager", AgentStatus.DONE)

    except Exception as e:
        logger.error(f"[IM Agent] Error: {e}")
        state.add_error("incident_manager", str(e))

    return state
