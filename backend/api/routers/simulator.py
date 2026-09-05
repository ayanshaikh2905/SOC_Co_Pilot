"""
api/routers/simulator.py
-------------------------
Log Simulator API Endpoints.

Routes:
  POST /simulator/trigger    — Trigger a manual attack scenario (1 of 8)
  GET  /simulator/scenarios  — List all 8 attack scenarios & 7 log sources
"""

import logging
from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from siem.simulator.simulator import SCENARIOS, LOG_SOURCES, simulate_manual_attack

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/simulator", tags=["Simulator"])


class TriggerScenarioRequest(BaseModel):
    scenario: str  # e.g. "bruteforce", "lateral_movement", "ransomware", "token_theft", etc.


@router.post("/trigger", summary="Trigger manual attack scenario")
def trigger_scenario(req: TriggerScenarioRequest):
    """
    Manually trigger an attack scenario (1 of 8) to generate synthetic
    security alerts and push them into the SOC pipeline in real time.
    """
    scenario_name = req.scenario.lower().replace(" ", "_").replace("-", "_")
    if scenario_name not in SCENARIOS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown scenario '{req.scenario}'. Available: {list(SCENARIOS.keys())}"
        )
    try:
        simulate_manual_attack(scenario_name)
        return {
            "status": "success",
            "scenario": scenario_name,
            "message": f"Attack scenario '{scenario_name}' triggered successfully."
        }
    except Exception as e:
        logger.error(f"Failed to trigger scenario {scenario_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/scenarios", summary="List available log sources and attack scenarios")
def list_scenarios():
    """Returns all 7 log sources and 8 attack scenarios supported by the simulator."""
    return {
        "log_sources": LOG_SOURCES,
        "scenarios": [
            {
                "name": name,
                "stages_count": len(stages),
                "stages": [s[0] for s in stages],
            }
            for name, stages in SCENARIOS.items()
        ]
    }
