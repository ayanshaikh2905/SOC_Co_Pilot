"""
backend/tests/test_threat_intel.py
----------------------------------
Unit tests for Threat Intelligence Client (VirusTotal / AbuseIPDB).
"""

import pytest
from siem.threat_intel.client import enrich_ip, enrich_incident_ips


@pytest.mark.asyncio
async def test_enrich_ip_mock_mode():
    res = await enrich_ip("185.220.101.5")
    assert isinstance(res, dict)
    assert res["ip"] == "185.220.101.5"
    assert "is_malicious" in res
    assert "abuse_confidence_score" in res
    assert "country_code" in res
    assert "isp" in res


@pytest.mark.asyncio
async def test_enrich_incident_ips_batch():
    ips = ["185.220.101.5", "104.21.1.1", "10.0.0.1"]
    res = await enrich_incident_ips(ips)
    assert isinstance(res, dict)
    assert len(res) == 3
    assert "185.220.101.5" in res
    assert res["185.220.101.5"]["ip"] == "185.220.101.5"
