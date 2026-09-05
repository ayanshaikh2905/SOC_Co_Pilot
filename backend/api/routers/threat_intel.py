"""
api/routers/threat_intel.py
-----------------------------
Real Cybersecurity Threat Intelligence API Endpoints.

Routes:
  GET  /threat-intel/lookup/{ip}   — Enrich single IP with ThreatFox, ip-api, VirusTotal & AbuseIPDB data
  POST /threat-intel/batch-lookup  — Enrich list of IPs concurrently
  GET  /threat-intel/live-iocs     — Real-time ThreatFox active malware IOCs feed (C2 IPs, hashes, malware)
  GET  /threat-intel/cisa-kev      — CISA Known Exploited Vulnerabilities feed
"""

import logging
from typing import List
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from siem.threat_intel.client import (
    enrich_ip,
    enrich_incident_ips,
    fetch_live_threatfox_iocs,
    fetch_cisa_kev_catalog,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/threat-intel", tags=["Threat Intelligence"])


class BatchLookupRequest(BaseModel):
    ips: List[str]


@router.get("/lookup/{ip}", summary="Enrich single IP with real threat intelligence")
async def lookup_ip(ip: str):
    """
    Query ThreatFox, ip-api, VirusTotal, and AbuseIPDB
    for reputation, abuse score, ISP, location, and malware tags of an IP.
    """
    try:
        return await enrich_ip(ip)
    except Exception as e:
        logger.error(f"Threat Intel lookup failed for {ip}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-lookup", summary="Enrich multiple IPs concurrently")
async def batch_lookup_ips(req: BatchLookupRequest):
    """
    Query Threat Intelligence for a list of IP addresses concurrently.
    Returns a dictionary mapping IP address to reputation results.
    """
    if not req.ips:
        return {}
    try:
        return await enrich_incident_ips(req.ips)
    except Exception as e:
        logger.error(f"Batch Threat Intel lookup failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/live-iocs", summary="Fetch real live active IOCs from ThreatFox")
async def get_live_iocs(limit: int = Query(25, ge=1, le=100)):
    """
    Fetches real live malware indicators of compromise (C2 IPs, hashes, domain IOCs)
    directly from Abuse.ch ThreatFox real-time cyber intelligence.
    """
    try:
        iocs = await fetch_live_threatfox_iocs(limit=limit)
        return {"count": len(iocs), "source": "Abuse.ch ThreatFox", "iocs": iocs}
    except Exception as e:
        logger.error(f"Failed to fetch live ThreatFox IOCs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cisa-kev", summary="Fetch CISA Known Exploited Vulnerabilities catalog")
async def get_cisa_kev(limit: int = Query(25, ge=1, le=100)):
    """
    Fetches real-time actively exploited CVE vulnerabilities from the US CISA official KEV catalog.
    """
    try:
        vulns = await fetch_cisa_kev_catalog(limit=limit)
        return {"count": len(vulns), "source": "CISA Known Exploited Vulnerabilities Catalog", "vulnerabilities": vulns}
    except Exception as e:
        logger.error(f"Failed to fetch CISA KEV catalog: {e}")
        raise HTTPException(status_code=500, detail=str(e))
