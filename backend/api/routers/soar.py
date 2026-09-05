"""
api/routers/soar.py
--------------------
SOAR API endpoints.

Routes:
  POST /soar/run            — Trigger a playbook for an incident
  GET  /soar/history        — Recent playbook execution history
  GET  /soar/playbooks      — List all available playbooks
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from soar.executor import soar_executor

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/soar", tags=["SOAR"])


class RunPlaybookRequest(BaseModel):
    incident_id: int
    scenario: str
    context: dict = {}


@router.post("/run", summary="Execute a SOAR playbook")
def run_playbook(req: RunPlaybookRequest):
    """
    Trigger the SOAR engine for a specific incident and scenario.

    The system will:
    1. Select the appropriate playbook based on the scenario
    2. Execute all steps (simulated)
    3. Return the full execution result with step-by-step status
    """
    try:
        result = soar_executor.run(
            incident_id=req.incident_id,
            scenario=req.scenario,
            context=req.context,
        )
        
        # Dispatch notification & broadcast WS event
        from soar.notifications import dispatch_soar_notification
        from api.state import get_flagged_incident_by_id
        from websocket.manager import ws_manager

        flagged = get_flagged_incident_by_id(req.incident_id)
        incident = flagged.incident if flagged else type("DummyIncident", (), {
            "IncidentId": req.incident_id,
            "alerts": [],
            "max_suspicion": 0.85,
            "unique_ips": [req.context.get("attacker_ip", "185.220.101.5")],
            "unique_devices": [req.context.get("target_device", "WKSTN-001")],
            "unique_accounts": [req.context.get("target_user", "admin@corp.local")],
        })()

        notif = dispatch_soar_notification(incident, result.to_dict())
        ws_manager.broadcast_sync({
            "type": "NEW_NOTIFICATION",
            "notification": notif.model_dump(),
        })

        return result.to_dict()
    except Exception as e:
        logger.error(f"SOAR run failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@router.get("/history", summary="Recent playbook executions")
def get_history(limit: int = 20):
    """Return the last N playbook execution results."""
    return soar_executor.get_history(limit=limit)


@router.get("/playbooks", summary="List available playbooks")
def list_playbooks():
    """Return all registered playbooks with their steps and applicable scenarios."""
    return soar_executor.list_playbooks()
