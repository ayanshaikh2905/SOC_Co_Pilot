"""
soar/notifications.py
---------------------
Industry-Grade SOC Notification Dispatcher & Audit Store.

Simulates enterprise notification dispatches to:
  - Slack (#soc-alerts)
  - PagerDuty (On-Call Security Team)
  - ITSM / ServiceNow (Incident Ticketing)
  - Firewall / EDR Webhooks (Automated Containment)
"""

import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class SOCNotification(BaseModel):
    id: str
    timestamp: str
    incident_id: int
    severity: str                   # CRITICAL, HIGH, MEDIUM, LOW
    priority: str                   # P1, P2, P3, P4
    title: str
    category: str
    playbook_name: str
    executed_actions: List[str]
    target_asset: str
    channels: List[Dict[str, str]]  # e.g. [{"name": "Slack #soc-alerts", "status": "DISPATCHED"}]
    read: bool = False


# In-memory Notification Store
_notifications: List[SOCNotification] = []


def dispatch_soar_notification(incident: Any, playbook_result: Dict[str, Any]) -> SOCNotification:
    """
    Creates an industry-grade notification audit record for automated SOAR execution,
    simulating dispatch to Enterprise Slack, PagerDuty, ServiceNow, and Firewalls.
    """
    inc_id = getattr(incident, "IncidentId", 0)
    alerts = getattr(incident, "alerts", [])
    max_susp = getattr(incident, "max_suspicion", 0.5)

    severity = "CRITICAL" if max_susp >= 0.75 else ("HIGH" if max_susp >= 0.5 else "MEDIUM")
    priority = "P1" if severity == "CRITICAL" else ("P2" if severity == "HIGH" else "P3")

    pb_name = playbook_result.get("playbook_name", "automated_containment_response")
    steps = playbook_result.get("steps", [])
    executed_actions = [f"{s.get('action', 'action')}: {s.get('result', 'executed')}" for s in steps] if steps else [
        "block_ip: Firewall rule deployed at perimeter",
        "disable_user: Account disabled in IAM",
        "isolate_device: EDR network isolation policy applied"
    ]

    ips = getattr(incident, "unique_ips", [])
    devices = getattr(incident, "unique_devices", [])
    users = getattr(incident, "unique_accounts", [])

    target_parts = []
    if ips: target_parts.append(f"IP: {ips[0]}")
    if devices: target_parts.append(f"Host: {devices[0]}")
    if users: target_parts.append(f"User: {users[0]}")
    target_asset = " | ".join(target_parts) if target_parts else "Internal Network"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    notif_id = f"NOTIF-{inc_id}-{len(_notifications) + 1:04d}"

    channels = [
        {"name": "Slack #soc-critical-alerts", "status": "DELIVERED"},
        {"name": "PagerDuty On-Call", "status": "TRIGGERED" if priority == "P1" else "SKIPPED"},
        {"name": "ServiceNow ITSM", "status": "TICKET_CREATED"},
        {"name": "Perimeter Firewall Webhook", "status": "RULE_APPLIED"},
    ]

    title = f"Automated SOAR Action: Executed '{pb_name}' for Incident #{inc_id}"

    notif = SOCNotification(
        id=notif_id,
        timestamp=now_str,
        incident_id=inc_id,
        severity=severity,
        priority=priority,
        title=title,
        category=alerts[0].Category if alerts and hasattr(alerts[0], "Category") else "SecurityResponse",
        playbook_name=pb_name,
        executed_actions=executed_actions,
        target_asset=target_asset,
        channels=channels,
        read=False,
    )

    _notifications.insert(0, notif) # Most recent first
    logger.info(f"[SOAR Dispatch] Created notification {notif_id} for Incident #{inc_id}")
    return notif


def get_all_notifications() -> List[SOCNotification]:
    return _notifications


def mark_notifications_as_read(notif_ids: Optional[List[str]] = None) -> int:
    global _notifications
    count = 0
    for n in _notifications:
        if notif_ids is None or n.id in notif_ids:
            if not n.read:
                n.read = True
                count += 1
    return count


def delete_notification(notif_id: str) -> bool:
    global _notifications
    initial_len = len(_notifications)
    _notifications = [n for n in _notifications if n.id != notif_id]
    return len(_notifications) < initial_len


def clear_all_notifications() -> int:
    global _notifications
    count = len(_notifications)
    _notifications = []
    return count


def get_notification_stats() -> Dict[str, Any]:
    total = len(_notifications)
    unread = sum(1 for n in _notifications if not n.read)
    critical = sum(1 for n in _notifications if n.severity == "CRITICAL")
    p1_count = sum(1 for n in _notifications if n.priority == "P1")
    return {
        "total": total,
        "unread": unread,
        "critical": critical,
        "p1_count": p1_count,
    }

