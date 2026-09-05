"""
siem/threat_intel/client.py
----------------------------
Real Cybersecurity Threat Intelligence Enrichment Engine.

Integrates:
  - Abuse.ch ThreatFox API (Real live IOC search: C2 IPs, malware families, threat actor tags) - FREE PUBLIC API
  - CISA Known Exploited Vulnerabilities Catalog (KEV) - FREE PUBLIC API
  - IP Geolocation & ASN Intelligence (ip-api.com) - FREE PUBLIC API
  - AbuseIPDB IP reputation lookup (when ABUSEIPDB_API_KEY is set)
  - VirusTotal IP/hash lookup (when VIRUSTOTAL_API_KEY is set)
  - Graceful fallback for offline testing

Usage:
    from siem.threat_intel.client import enrich_ip, fetch_live_threatfox_iocs, fetch_cisa_kev_catalog
    result = await enrich_ip("185.220.101.1")
"""

import asyncio
import logging
import random
from typing import Optional, List, Dict, Any
from datetime import datetime

import httpx

from config.settings import settings

logger = logging.getLogger(__name__)


# ── Real Public Threat Intel API Clients ─────────────────────────────────────

async def _threatfox_lookup(ip: str, client: httpx.AsyncClient) -> Optional[dict]:
    """
    Query Abuse.ch ThreatFox API for real live IOC records matching an IP address.
    No API key required!
    """
    try:
        resp = await client.post(
            "https://threatfox-api.abuse.ch/v1/",
            json={"query": "search_ioc", "search_term": ip},
            headers={"Content-Type": "application/json"},
            timeout=5.0,
        )
        if resp.status_code == 200:
            res_json = resp.json()
            if res_json.get("query_status") == "ok":
                data = res_json.get("data", [])
                iocs = []
                malware_names = set()
                threat_types = set()
                for item in data:
                    malware = item.get("malware_printable") or item.get("malware")
                    if malware:
                        malware_names.add(malware)
                    ttype = item.get("threat_type_printable") or item.get("threat_type")
                    if ttype:
                        threat_types.add(ttype)
                    iocs.append({
                        "id": item.get("id"),
                        "ioc": item.get("ioc"),
                        "threat_type": ttype,
                        "malware": malware,
                        "confidence_level": item.get("confidence_level", 0),
                        "first_seen": item.get("first_seen"),
                        "reporter": item.get("reporter"),
                    })
                return {
                    "threatfox_found": True,
                    "threatfox_iocs": iocs,
                    "malware_families": list(malware_names),
                    "threat_types": list(threat_types),
                    "threatfox_confidence": max((i.get("confidence_level", 0) for i in iocs), default=0),
                }
    except Exception as e:
        logger.debug(f"ThreatFox lookup failed for {ip}: {e}")
    return {"threatfox_found": False, "threatfox_iocs": [], "malware_families": [], "threat_types": []}


async def _ip_geolocation_lookup(ip: str, client: httpx.AsyncClient) -> Optional[dict]:
    """
    Query ip-api.com for real IP geolocation, ISP, ASN, proxy & hosting indicators.
    No API key required!
    """
    # Skip private/local IPs
    if ip.startswith(("127.", "10.", "192.168.", "172.16.", "localhost")):
        return {
            "country_code": "US",
            "isp": "Local Private Network",
            "usage_type": "Internal",
            "is_proxy": False,
            "is_hosting": False,
        }

    try:
        resp = await client.get(
            f"http://ip-api.com/json/{ip}?fields=status,message,countryCode,isp,org,as,mobile,proxy,hosting",
            timeout=5.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            if data.get("status") == "success":
                is_proxy = data.get("proxy", False)
                is_hosting = data.get("hosting", False)
                usage = "Hosting/VPN" if is_hosting else ("Proxy" if is_proxy else "Residential/Corporate")
                return {
                    "country_code": data.get("countryCode", "US"),
                    "isp": data.get("isp") or data.get("org") or "Unknown ISP",
                    "asn": data.get("as", ""),
                    "usage_type": usage,
                    "is_proxy": is_proxy,
                    "is_hosting": is_hosting,
                }
    except Exception as e:
        logger.debug(f"ip-api lookup failed for {ip}: {e}")
    return None


async def _abuseipdb_lookup(ip: str, client: httpx.AsyncClient) -> Optional[dict]:
    """Query AbuseIPDB for IP reputation if ABUSEIPDB_API_KEY is configured."""
    if not settings.ABUSEIPDB_API_KEY:
        return None
    try:
        resp = await client.get(
            "https://api.abuseipdb.com/api/v2/check",
            params={"ipAddress": ip, "maxAgeInDays": 90},
            headers={"Key": settings.ABUSEIPDB_API_KEY, "Accept": "application/json"},
            timeout=5.0,
        )
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            return {
                "abuse_confidence_score": data.get("abuseConfidenceScore", 0),
                "country_code": data.get("countryCode", ""),
                "isp": data.get("isp", ""),
                "usage_type": data.get("usageType", ""),
                "total_reports": data.get("totalReports", 0),
                "last_reported": data.get("lastReportedAt", ""),
            }
    except Exception as e:
        logger.warning(f"AbuseIPDB lookup failed for {ip}: {e}")
    return None


async def _virustotal_lookup(ip: str, client: httpx.AsyncClient) -> Optional[dict]:
    """Query VirusTotal for IP reputation if VIRUSTOTAL_API_KEY is configured."""
    if not settings.VIRUSTOTAL_API_KEY:
        return None
    try:
        resp = await client.get(
            f"https://www.virustotal.com/api/v3/ip_addresses/{ip}",
            headers={"x-apikey": settings.VIRUSTOTAL_API_KEY},
            timeout=5.0,
        )
        if resp.status_code == 200:
            stats = resp.json().get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
            return {
                "virustotal_detections": stats.get("malicious", 0),
                "virustotal_total": sum(stats.values()),
            }
    except Exception as e:
        logger.warning(f"VirusTotal lookup failed for {ip}: {e}")
    return None


# ── Global Live Threat Feed Fetchers ──────────────────────────────────────────

async def fetch_live_threatfox_iocs(limit: int = 25) -> List[Dict[str, Any]]:
    """
    Fetch recent active malware IOCs from Abuse.ch ThreatFox live feed.
    No API key required!
    """
    try:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            resp = await client.get(
                "https://threatfox.abuse.ch/export/json/recent/",
                timeout=8.0,
            )
            if resp.status_code == 200:
                json_data = resp.json()
                iocs = []
                for key, items in json_data.items():
                    if isinstance(items, list):
                        for item in items:
                            iocs.append({
                                "id": key,
                                "ioc": item.get("ioc_value"),
                                "threat_type": item.get("threat_type"),
                                "malware": item.get("malware_printable") or item.get("malware"),
                                "confidence_level": item.get("confidence_level", 0),
                                "first_seen": item.get("first_seen_utc"),
                                "reporter": item.get("reporter"),
                            })
                            if len(iocs) >= limit:
                                break
                    if len(iocs) >= limit:
                        break
                return iocs
    except Exception as e:
        logger.warning(f"Failed to fetch live ThreatFox IOCs: {e}")
    return []


async def fetch_cisa_kev_catalog(limit: int = 25) -> List[Dict[str, Any]]:
    """
    Fetch current Known Exploited Vulnerabilities (KEV) from US CISA official catalog.
    No API key required!
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
                timeout=6.0,
            )
            if resp.status_code == 200:
                data = resp.json().get("vulnerabilities", [])
                # Return most recently added vulnerabilities
                return sorted(data, key=lambda x: x.get("dateAdded", ""), reverse=True)[:limit]
    except Exception as e:
        logger.warning(f"Failed to fetch CISA KEV catalog: {e}")
    return []


# ── Synthetic Fallback ────────────────────────────────────────────────────────

_MOCK_COUNTRIES = ["RU", "CN", "BR", "KP", "IR", "UA", "RO"]
_MOCK_CATEGORIES = ["malware", "phishing", "botnet", "scanning", "brute-force"]

def _mock_ip_reputation(ip: str) -> dict:
    seed = sum(ord(c) for c in ip)
    rng = random.Random(seed)
    is_malicious = rng.random() > 0.6
    abuse_score = rng.randint(70, 100) if is_malicious else rng.randint(0, 20)

    return {
        "ip": ip,
        "is_malicious": is_malicious,
        "abuse_confidence_score": abuse_score,
        "country_code": rng.choice(_MOCK_COUNTRIES) if is_malicious else "US",
        "isp": rng.choice(["Tor Exit Node", "Hosting Provider", "VPN Service", "Cloud Infrastructure"]),
        "usage_type": rng.choice(["Hosting", "Data Center", "VPN", "Tor"]),
        "total_reports": rng.randint(50, 500) if is_malicious else rng.randint(0, 5),
        "last_reported": datetime.now().isoformat(),
        "categories": rng.sample(_MOCK_CATEGORIES, k=rng.randint(1, 3)) if is_malicious else [],
        "virustotal_detections": rng.randint(5, 30) if is_malicious else 0,
        "virustotal_total": 80,
        "source": "fallback",
    }


# ── Public Interface ────────────────────────────────────────────────────────

async def enrich_ip(ip: str) -> dict:
    """
    Enrich an IP address with real threat intelligence from ThreatFox, ip-api, AbuseIPDB, and VirusTotal.
    """
    result = {
        "ip": ip,
        "is_malicious": False,
        "abuse_confidence_score": 0,
        "country_code": "US",
        "isp": "Unknown",
        "usage_type": "Unknown",
        "total_reports": 0,
        "categories": [],
        "virustotal_detections": 0,
        "malware_families": [],
        "threatfox_iocs": [],
        "source": "live",
    }

    try:
        async with httpx.AsyncClient() as client:
            threatfox_task = _threatfox_lookup(ip, client)
            geo_task = _ip_geolocation_lookup(ip, client)
            abuse_task = _abuseipdb_lookup(ip, client)
            vt_task = _virustotal_lookup(ip, client)

            tf_data, geo_data, abuse_data, vt_data = await asyncio.gather(
                threatfox_task, geo_task, abuse_task, vt_task, return_exceptions=True
            )

        has_live_data = False

        if isinstance(geo_data, dict) and geo_data.get("country_code"):
            result.update(geo_data)
            has_live_data = True

        if isinstance(tf_data, dict) and tf_data.get("threatfox_found"):
            result["threatfox_iocs"] = tf_data.get("threatfox_iocs", [])
            result["malware_families"] = tf_data.get("malware_families", [])
            result["categories"].extend(tf_data.get("threat_types", []))
            if tf_data.get("threatfox_confidence", 0) > 40:
                result["is_malicious"] = True
                result["abuse_confidence_score"] = max(result["abuse_confidence_score"], tf_data["threatfox_confidence"])
            has_live_data = True

        if isinstance(abuse_data, dict):
            result.update(abuse_data)
            has_live_data = True

        if isinstance(vt_data, dict):
            result.update(vt_data)
            has_live_data = True

        if result.get("abuse_confidence_score", 0) > 50 or result.get("virustotal_detections", 0) > 5:
            result["is_malicious"] = True

        if not has_live_data and settings.TI_MOCK_MODE:
            return _mock_ip_reputation(ip)

        return result

    except Exception as e:
        logger.warning(f"Live threat intel enrichment failed for {ip}: {e}")
        return _mock_ip_reputation(ip)


async def enrich_incident_ips(ip_list: list[str]) -> dict[str, dict]:
    """Enrich multiple IPs concurrently."""
    tasks = [enrich_ip(ip) for ip in ip_list]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return {
        ip: (result if isinstance(result, dict) else {"ip": ip, "error": str(result)})
        for ip, result in zip(ip_list, results)
    }
