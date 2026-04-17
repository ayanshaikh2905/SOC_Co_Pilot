"""
api/routers/summary.py
----------------------
POST /incidents/{id}/summarize
    — triggers LLM summarisation for a specific incident and returns
      a structured LLMSummaryResponse.
"""

import asyncio
import logging

from fastapi import APIRouter, HTTPException

from api.models import LLMSummaryResponse
from api.state import get_flagged_incidents
from llm.client import get_summary
from llm.parser import parse_llm_response
from llm.prompt_builder import build_prompt

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/incidents", tags=["LLM Summarization"])


@router.post(
    "/{incident_id}/summarize",
    response_model=LLMSummaryResponse,
    summary="Generate an LLM-powered incident summary",
)
def summarize_incident(incident_id: int):
    """
    Builds a structured prompt from the incident's alerts and detection flags,
    sends it to the configured LLM (Gemini or OpenAI), and returns a parsed
    SOC-grade summary.

    Returns a mock response if no API key is configured.
    """
    all_fi = get_flagged_incidents()
    fi = next((fi for fi in all_fi if fi.incident.IncidentId == incident_id), None)

    if fi is None:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found.")

    # Build prompt
    prompt = build_prompt(fi)
    logger.info("Requesting LLM summary for incident %d …", incident_id)

    # Call LLM (run async in sync context)
    try:
        raw_response = asyncio.run(get_summary(prompt))
    except Exception as exc:
        logger.error("LLM call failed for incident %d: %s", incident_id, exc)
        raise HTTPException(status_code=502, detail=f"LLM call failed: {exc}")

    # Parse response
    summary = parse_llm_response(raw_response)
    
    # Ensure assets are serialized correctly for the response model
    serialized_assets = []
    for asset in (summary.affected_assets or []):
        if hasattr(asset, "model_dump"): # Pydantic V2
            serialized_assets.append(asset.model_dump())
        elif hasattr(asset, "dict"):     # Pydantic V1 fallback
            serialized_assets.append(asset.dict())
        else:
            serialized_assets.append(asset)

    logger.info(
        "Summary validated for incident %d — confidence: %s, assets: %d",
        incident_id, summary.confidence_level, len(serialized_assets),
    )

    return LLMSummaryResponse(
        IncidentId=incident_id,
        situation_summary=summary.situation_summary,
        confidence_level=summary.confidence_level,
        confidence_justification=summary.confidence_justification,
        most_likely_scenario=summary.most_likely_scenario,
        affected_assets=serialized_assets,
        recommended_remediation=summary.recommended_remediation,
        escalation_priority=summary.escalation_priority,
        parse_error=summary.parse_error,
    )
