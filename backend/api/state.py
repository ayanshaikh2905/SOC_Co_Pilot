"""
api/state.py
------------
Global in-memory state for the API, now updated for real-time streaming.
"""

import asyncio
import logging
from typing import List, Optional, Dict

from fastapi import WebSocket

from data.schema import Alert, Incident, FlaggedIncident
from engine.correlator import correlate_alerts
from engine.detector import detect
from engine.generator import set_alert_callback, simulation_loop

logger = logging.getLogger(__name__)

# ── Singleton state ────────────────────────────────────────────────────────
_all_alerts: List[Alert] = []
_incidents_by_id: Dict[int, Incident] = {}
_flagged_incidents_by_id: Dict[int, FlaggedIncident] = {}

_active_websockets: List[WebSocket] = []
_simulation_task: Optional[asyncio.Task] = None

def load_pipeline() -> None:
    """
    Run the initial SOC pipeline and start the background simulation.
    Called once at API startup via FastAPI lifespan.
    """
    logger.info("=== SOC Co-Pilot Pipeline Starting ===")

    # Load initial batch of data
    import os
    from pathlib import Path
    csv_path = os.getenv("DATASET_PATH", "data/raw/GUIDE_Train.csv")
    if not Path(csv_path).exists():
        logger.info("Dataset not found — generating synthetic data …")
        from data.generate_synthetic import generate
        generate()

    from data.loader import load_alerts
    df = load_alerts()

    from engine.ingestor import ingest_alerts
    initial_alerts = ingest_alerts(df)
    
    _all_alerts.extend(initial_alerts)
    
    incidents = correlate_alerts(initial_alerts)
    for inc in incidents:
        _incidents_by_id[inc.IncidentId] = inc
        
    flagged = detect(incidents)
    for fi in flagged:
        _flagged_incidents_by_id[fi.incident.IncidentId] = fi

    logger.info(
        "=== Initial Pipeline complete: %d incidents (%d flagged) ===",
        len(_flagged_incidents_by_id), sum(1 for fi in _flagged_incidents_by_id.values() if fi.flags),
    )

    # Setup real-time callback and start simulation
    set_alert_callback(handle_new_alert)
    
    global _simulation_task
    loop = asyncio.get_running_loop()
    _simulation_task = loop.create_task(simulation_loop())

def get_flagged_incidents() -> List[FlaggedIncident]:
    """Return the currently cached pipeline output."""
    if not _flagged_incidents_by_id:
        return []
    
    # Sort: heavily flagged incidents first, then by max suspicion descending
    results = list(_flagged_incidents_by_id.values())
    results.sort(
        key=lambda fi: (len(fi.flags), fi.incident.max_suspicion),
        reverse=True,
    )
    return results

def get_flagged_incident_by_id(incident_id: int) -> Optional[FlaggedIncident]:
    return _flagged_incidents_by_id.get(incident_id)

# ── Real-Time Event Handling ───────────────────────────────────────────────

def handle_new_alert(alert: Alert):
    """
    Called by the log generator whenever a new alert occurs.
    Incrementally updates the state and broadcasts to WebSockets.
    """
    _all_alerts.append(alert)
    
    incident_id = alert.IncidentId
    
    # Simple incremental update: grab all alerts for this ID, correlate, detect
    alerts_for_id = [a for a in _all_alerts if a.IncidentId == incident_id]
    
    new_incidents = correlate_alerts(alerts_for_id)
    if not new_incidents:
        return
        
    incident = new_incidents[0]
    _incidents_by_id[incident_id] = incident
    
    flagged = detect([incident])[0]
    
    # See if there are new flags compared to the old state
    old_flag_count = 0
    if incident_id in _flagged_incidents_by_id:
        old_flag_count = len(_flagged_incidents_by_id[incident_id].flags)
        
    _flagged_incidents_by_id[incident_id] = flagged
    
    # Notify connected clients
    message = {
        "type": "NEW_ALERT",
        "alert": alert.model_dump(),
        "incident_update": flagged.model_dump()
    }
    
    # Broadcast asynchronously
    loop = asyncio.get_running_loop()
    for ws in _active_websockets:
        loop.create_task(ws.send_json(message))

# ── WebSocket Management ───────────────────────────────────────────────────

async def connect_websocket(ws: WebSocket):
    await ws.accept()
    _active_websockets.append(ws)
    logger.info(f"WebSocket connected. Total active: {len(_active_websockets)}")

async def disconnect_websocket(ws: WebSocket):
    if ws in _active_websockets:
        _active_websockets.remove(ws)
        logger.info(f"WebSocket disconnected. Total active: {len(_active_websockets)}")
