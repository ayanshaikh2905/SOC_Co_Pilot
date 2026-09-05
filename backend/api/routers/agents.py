"""
api/routers/agents.py
----------------------
Multi-Agent Orchestration API endpoints.

Routes:
  POST /agents/run          — Run the full multi-agent pipeline for an incident
  GET  /agents/status/{id} — Get cached pipeline result for an incident
"""

import asyncio
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/agents", tags=["Agentic AI"])

# ── In-memory result cache (incident_id → result dict) ───────────────────────
_pipeline_cache: dict[int, dict] = {}
_running: set[int] = set()


class RunAgentsRequest(BaseModel):
    incident_id: int
    user_query: Optional[str] = ""
    force: bool = False          # Force re-run even if cached


class AgentRunResponse(BaseModel):
    incident_id: int
    status: str                  # "running" | "completed" | "error"
    message: str
    result: Optional[dict] = None


def _run_and_cache(incident_id: int, user_query: str):
    """Synchronously run the pipeline and cache result (runs in thread pool)."""
    try:
        from agents.orchestrator import run_pipeline
        state = run_pipeline(incident_id=incident_id, user_query=user_query)

        _pipeline_cache[incident_id] = {
            "incident_id": incident_id,
            "status": "completed",
            "risk_score": state.risk_score,
            "risk_label": state.risk_label,
            "risk_confidence": state.risk_confidence,
            "priority": state.priority,
            "risk_summary": state.risk_summary,
            "ti_summary": state.ti_summary,
            "ti_results": state.ti_results,
            "hunter_summary": state.hunter_summary,
            "hunter_findings": state.hunter_findings,
            "mitre_summary": state.mitre_summary,
            "mitre_techniques": state.mitre_techniques,
            "response_summary": state.response_summary,
            "playbook_result": state.playbook_result,
            "executive_summary": state.executive_summary,
            "report": state.report,
            "timeline": state.timeline,
            "ml_explanation": state.ml_explanation,
            "agent_statuses": state.agent_statuses,
            "errors": state.errors,
        }
        logger.info(f"[Agents API] Pipeline completed for incident {incident_id}")
    except Exception as e:
        logger.error(f"[Agents API] Pipeline failed for incident {incident_id}: {e}")
        _pipeline_cache[incident_id] = {
            "incident_id": incident_id,
            "status": "error",
            "error": str(e),
        }
    finally:
        _running.discard(incident_id)


@router.post("/run", summary="Run multi-agent SOC analysis pipeline")
async def run_agents(req: RunAgentsRequest, background_tasks: BackgroundTasks):
    """
    Trigger the full multi-agent analysis pipeline for a given incident.
    The pipeline runs in the background; poll GET /agents/status/{id} for results.

    Pipeline stages:
    1. Incident Manager — load & validate
    2. Threat Intel Agent — IP enrichment
    3. Threat Hunter — IOC detection
    4. MITRE Mapper — technique mapping
    5. Risk Assessor — composite score
    6. Response Executor — SOAR playbook
    7. Report Generator — executive summary
    """
    iid = req.incident_id

    # Return cached result if available and force=False
    if not req.force and iid in _pipeline_cache:
        cached = _pipeline_cache[iid]
        if cached.get("status") == "completed":
            return AgentRunResponse(
                incident_id=iid,
                status="completed",
                message="Returning cached result. Use force=true to re-run.",
                result=cached,
            )

    if iid in _running:
        return AgentRunResponse(
            incident_id=iid,
            status="running",
            message="Pipeline already running for this incident.",
        )

    _running.add(iid)
    _pipeline_cache[iid] = {"incident_id": iid, "status": "running"}

    # Run in thread pool to avoid blocking the event loop
    loop = asyncio.get_running_loop()
    loop.run_in_executor(None, _run_and_cache, iid, req.user_query or "")

    return AgentRunResponse(
        incident_id=iid,
        status="running",
        message=f"Pipeline started for incident {iid}. Poll /agents/status/{iid} for results.",
    )


@router.get("/status/{incident_id}", summary="Get pipeline result for an incident")
def get_status(incident_id: int):
    """Return the cached pipeline result. Returns 202 if still running, 404 if not started."""
    result = _pipeline_cache.get(incident_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"No pipeline result for incident {incident_id}. Start with POST /agents/run"
        )
    return result


@router.get("/cache", summary="List all cached pipeline results")
def list_cache():
    """Return incident IDs with cached results and their statuses."""
    return [
        {"incident_id": k, "status": v.get("status"), "risk_label": v.get("risk_label")}
        for k, v in _pipeline_cache.items()
    ]
