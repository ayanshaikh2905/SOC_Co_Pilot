"""
soar/actions/executor.py
-------------------------
Simulated action executor.
All actions are SIMULATED — they do NOT affect real systems.

Each action logs what it *would* do and returns a result string.
This makes the system safe for demos and academic use while being
architecturally realistic (the same interface would call real APIs in prod).
"""

import logging
import random
from datetime import datetime

logger = logging.getLogger(__name__)

# ── Simulated action registry ──────────────────────────────────────────────

def _block_ip(params: dict, context: dict) -> str:
    ip = params.get("ip") or context.get("attacker_ip", "0.0.0.0")
    rule_id = f"FW-BLOCK-{random.randint(10000, 99999)}"
    logger.info(f"[SIMULATED] Blocking IP {ip} → Firewall rule {rule_id} created")
    return f"IP {ip} blocked via simulated firewall rule {rule_id}"


def _unblock_ip(params: dict, context: dict) -> str:
    ip = params.get("ip") or context.get("attacker_ip", "0.0.0.0")
    logger.info(f"[SIMULATED] Unblocking IP {ip}")
    return f"IP {ip} unblocked"


def _disable_user(params: dict, context: dict) -> str:
    user = params.get("user") or context.get("target_user", "unknown@corp.local")
    ticket = f"IAM-{random.randint(1000, 9999)}"
    logger.info(f"[SIMULATED] Disabling user account {user} → Ticket {ticket}")
    return f"User {user} disabled in IAM system. Ticket: {ticket}"


def _reset_password(params: dict, context: dict) -> str:
    user = params.get("user") or context.get("target_user", "unknown@corp.local")
    logger.info(f"[SIMULATED] Forcing password reset for {user}")
    return f"Password reset email sent to {user}"


def _isolate_device(params: dict, context: dict) -> str:
    device = params.get("device") or context.get("target_device", "UNKNOWN-DEVICE")
    logger.info(f"[SIMULATED] Isolating device {device} from network")
    return f"Device {device} isolated from corporate network (EDR policy applied)"


def _notify_analyst(params: dict, context: dict) -> str:
    severity = params.get("severity", "HIGH")
    message = params.get("message", "Automated SOAR notification")
    channel = params.get("channel", "SOC-Alerts-Slack")
    logger.info(f"[SIMULATED] Notifying analyst: [{severity}] {message}")
    return f"Analyst notified via {channel}: [{severity}] {message}"


def _create_ticket(params: dict, context: dict) -> str:
    title = params.get("title", f"Incident {context.get('incident_id', '?')} — Automated")
    priority = params.get("priority", "High")
    ticket_id = f"INC-{random.randint(100000, 999999)}"
    logger.info(f"[SIMULATED] Creating ITSM ticket {ticket_id}: {title}")
    return f"Ticket {ticket_id} created with priority {priority}: {title}"


def _quarantine_email(params: dict, context: dict) -> str:
    email_id = params.get("email_id", f"MSG-{random.randint(1000,9999)}")
    logger.info(f"[SIMULATED] Quarantining email {email_id}")
    return f"Email {email_id} moved to quarantine"


def _revoke_token(params: dict, context: dict) -> str:
    user = params.get("user") or context.get("target_user", "unknown@corp.local")
    logger.info(f"[SIMULATED] Revoking all OAuth/session tokens for {user}")
    return f"All active tokens revoked for {user}"


def _take_snapshot(params: dict, context: dict) -> str:
    device = params.get("device") or context.get("target_device", "UNKNOWN-DEVICE")
    snap_id = f"SNAP-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    logger.info(f"[SIMULATED] Taking forensic snapshot of {device} → {snap_id}")
    return f"Forensic disk snapshot {snap_id} captured from {device}"


def _generate_report(params: dict, context: dict) -> str:
    incident_id = context.get("incident_id", "?")
    report_id = f"RPT-{random.randint(10000, 99999)}"
    logger.info(f"[SIMULATED] Generating incident report {report_id} for incident {incident_id}")
    return f"Incident report {report_id} generated and saved to SOC repository"


def _mark_contained(params: dict, context: dict) -> str:
    incident_id = context.get("incident_id", "?")
    logger.info(f"[SIMULATED] Marking incident {incident_id} as CONTAINED")
    return f"Incident {incident_id} status updated to CONTAINED"


# ── Action registry ────────────────────────────────────────────────────────

_ACTION_REGISTRY: dict = {
    "block_ip":         _block_ip,
    "unblock_ip":       _unblock_ip,
    "disable_user":     _disable_user,
    "reset_password":   _reset_password,
    "isolate_device":   _isolate_device,
    "notify_analyst":   _notify_analyst,
    "create_ticket":    _create_ticket,
    "quarantine_email": _quarantine_email,
    "revoke_token":     _revoke_token,
    "take_snapshot":    _take_snapshot,
    "generate_report":  _generate_report,
    "mark_contained":   _mark_contained,
}


def execute_action(action_name: str, params: dict, context: dict) -> str:
    """
    Execute a named SOAR action (simulated).

    Parameters
    ----------
    action_name : str
        Name of the action (must be in _ACTION_REGISTRY)
    params : dict
        Action-specific parameters
    context : dict
        Incident context (ip, user, device, etc.)

    Returns
    -------
    str — human-readable result of the action
    """
    fn = _ACTION_REGISTRY.get(action_name)
    if fn is None:
        raise ValueError(f"Unknown SOAR action: '{action_name}'. "
                         f"Available: {list(_ACTION_REGISTRY.keys())}")
    return fn(params, context)


def list_actions() -> list[str]:
    """Return all available action names."""
    return list(_ACTION_REGISTRY.keys())
