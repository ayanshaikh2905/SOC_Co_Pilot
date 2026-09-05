"""
api/state.py
------------
Global in-memory state for the API, now updated for real-time streaming.
Uses the centralized ConnectionManager for all WebSocket broadcasts.
"""

import asyncio
import logging
from typing import List, Optional, Dict

from fastapi import WebSocket

from data.schema import Alert, Incident, FlaggedIncident
from siem.correlator import correlate_alerts
from siem.detector import detect
from siem.simulator.simulator import set_alert_callback, simulation_loop

logger = logging.getLogger(__name__)

# Singleton state
_all_alerts: List[Alert] = []
_incidents_by_id: Dict[int, Incident] = {}
_flagged_incidents_by_id: Dict[int, FlaggedIncident] = {}

_simulation_task: Optional[asyncio.Task] = None


def load_pipeline() -> None:
    """
    Run the initial SOC pipeline and start the background simulation.
    Called once at API startup via FastAPI lifespan.
    """
    logger.info("=== SOC Co-Pilot Pipeline Starting ===")

    # Initialize Database Schema
    try:
        from db.database import init_db
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(init_db())
        else:
            asyncio.run(init_db())
    except Exception as db_err:
        logger.warning(f"Database initialization warning: {db_err}")

    import os
    from pathlib import Path
    csv_path = os.getenv("DATASET_PATH", "data/raw/GUIDE_Train.csv")
    if not Path(csv_path).exists():
        logger.info("Dataset not found - generating synthetic data")
        from data.generate_synthetic import generate
        generate()

    from data.loader import load_alerts
    df = load_alerts()

    from siem.ingestor import ingest_alerts
    initial_alerts = ingest_alerts(df)

    _all_alerts.extend(initial_alerts)

    incidents = correlate_alerts(initial_alerts)
    for inc in incidents:
        _incidents_by_id[inc.IncidentId] = inc

    flagged = detect(incidents)
    for fi in flagged:
        _flagged_incidents_by_id[fi.incident.IncidentId] = fi

    # Dispatch initial SOAR notifications for top flagged incidents
    from soar.executor import soar_executor
    from soar.notifications import dispatch_soar_notification
    for fi in flagged[:5]:
        inc = fi.incident
        alerts = inc.alerts
        cat = alerts[0].Category if alerts and hasattr(alerts[0], "Category") else "bruteforce"
        context = {
            "attacker_ip": inc.unique_ips[0] if inc.unique_ips else "185.220.101.5",
            "target_user": inc.unique_accounts[0] if inc.unique_accounts else "admin@corp.local",
            "target_device": inc.unique_devices[0] if inc.unique_devices else "WKSTN-001",
        }
        pb_res = soar_executor.run(inc.IncidentId, cat, context)
        dispatch_soar_notification(inc, pb_res.to_dict())

    logger.info(
        "=== Initial Pipeline complete: %d incidents (%d flagged) ===",
        len(_flagged_incidents_by_id),
        sum(1 for fi in _flagged_incidents_by_id.values() if fi.flags),
    )

    set_alert_callback(handle_new_alert)

    global _simulation_task
    loop = asyncio.get_running_loop()
    _simulation_task = loop.create_task(simulation_loop())


def get_flagged_incidents() -> List[FlaggedIncident]:
    """Return the currently cached pipeline output, sorted by severity."""
    if not _flagged_incidents_by_id:
        return []
    results = list(_flagged_incidents_by_id.values())
    results.sort(
        key=lambda fi: (len(fi.flags), fi.incident.max_suspicion),
        reverse=True,
    )
    return results


def get_flagged_incident_by_id(incident_id: int) -> Optional[FlaggedIncident]:
    return _flagged_incidents_by_id.get(incident_id)


def handle_new_alert(alert: Alert) -> None:
    """
    Called by the log generator whenever a new alert occurs.
    Incrementally updates the state and broadcasts to all WebSocket clients.
    """
    _all_alerts.append(alert)
    incident_id = alert.IncidentId

    alerts_for_id = [a for a in _all_alerts if a.IncidentId == incident_id]
    new_incidents = correlate_alerts(alerts_for_id)
    if not new_incidents:
        return

    incident = new_incidents[0]
    _incidents_by_id[incident_id] = incident
    flagged = detect([incident])[0]
    _flagged_incidents_by_id[incident_id] = flagged

    # Automated SOAR Execution & Notification Dispatching
    from soar.executor import soar_executor
    from soar.notifications import dispatch_soar_notification

    scenario = alert.Category if hasattr(alert, "Category") else "bruteforce"
    context = {
        "attacker_ip": alert.IpAddress or "185.220.101.5",
        "target_user": alert.AccountUpn or "admin@corp.local",
        "target_device": alert.DeviceName or "WKSTN-001",
    }
    pb_result = soar_executor.run(incident_id, scenario, context)
    notif = dispatch_soar_notification(incident, pb_result.to_dict())

    from websocket.manager import ws_manager
    ws_manager.broadcast_sync({
        "type": "NEW_ALERT",
        "alert": alert.model_dump(),
        "incident_update": flagged.model_dump(),
        "notification": notif.model_dump(),
    })


def broadcast_agent_progress(incident_id: int, agent: str, status: str, detail: str = "") -> None:
    """Broadcast real-time agent pipeline progress to all WebSocket clients."""
    from websocket.manager import ws_manager
    ws_manager.broadcast_sync({
        "type": "AGENT_PROGRESS",
        "incident_id": incident_id,
        "agent": agent,
        "status": status,
        "detail": detail,
    })


async def connect_websocket(ws: WebSocket) -> None:
    from websocket.manager import ws_manager
    await ws_manager.connect(ws)


async def disconnect_websocket(ws: WebSocket) -> None:
    from websocket.manager import ws_manager
    await ws_manager.disconnect(ws)
