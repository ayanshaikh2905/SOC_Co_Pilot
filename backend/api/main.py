"""
api/main.py
-----------
FastAPI application entry point.

Startup sequence:
  1. Run the full SOC pipeline (load → ingest → correlate → detect)
  2. Serve REST endpoints for the frontend

Run with:
    uvicorn api.main:app --reload
Swagger UI:
    http://127.0.0.1:8000/docs
"""

import sys
import os
import logging

# Ensure backend directory is on sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from api.routers import alerts, auth, incidents, summary, chat, ws, soar, explain, agents, threat_intel, simulator, notifications
from api.state import load_pipeline

# ── Logging config ─────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Lifespan: run pipeline on startup ─────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs the full SOC data pipeline once before accepting requests."""
    load_pipeline()
    yield
    logger.info("SOC Co-Pilot shutting down.")


# ── App definition ─────────────────────────────────────────────────────────
app = FastAPI(
    title="AI-Driven Autonomous SOC Platform API",
    description=(
        "AI-Driven Autonomous SOC Platform with SIEM, SOAR, and Agentic AI. "
        "Features: real-time log simulation, XGBoost incident classification, "
        "SHAP explainability, LangGraph multi-agent orchestration, "
        "SOAR playbook automation, and MITRE ATT&CK mapping."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# ── CORS (allow React frontend on localhost:5173) ──────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ───────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(incidents.router)
app.include_router(alerts.router)
app.include_router(summary.router)
app.include_router(chat.router)
app.include_router(ws.router)
app.include_router(soar.router)
app.include_router(explain.router)
app.include_router(agents.router)
app.include_router(threat_intel.router)
app.include_router(simulator.router)
app.include_router(notifications.router)


# ── Health check ───────────────────────────────────────────────────────────
@app.get("/health", tags=["Meta"], summary="Health check")
def health():
    return {"status": "ok", "service": "AI SOC Platform API", "version": "2.0.0"}


# ── Stats endpoint ─────────────────────────────────────────────────────────
@app.get("/stats", tags=["Meta"], summary="Pipeline statistics")
def stats():
    """Returns high-level statistics about the loaded dataset."""
    from api.state import get_flagged_incidents
    all_fi = get_flagged_incidents()

    total = len(all_fi)
    flagged = sum(1 for fi in all_fi if fi.flags)
    total_alerts = sum(fi.incident.alert_count for fi in all_fi)
    grade_counts: dict[str, int] = {}
    severity_counts: dict[str, int] = {}

    for fi in all_fi:
        grade = fi.incident.IncidentGrade
        grade_counts[grade] = grade_counts.get(grade, 0) + 1
        for flag in fi.flags:
            s = flag.severity
            severity_counts[s] = severity_counts.get(s, 0) + 1

    return {
        "total_incidents": total,
        "flagged_incidents": flagged,
        "total_alerts": total_alerts,
        "incident_grades": grade_counts,
        "flag_severity_breakdown": severity_counts,
    }
 
