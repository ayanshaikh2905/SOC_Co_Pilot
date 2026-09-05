"""
api/routers/notifications.py
-----------------------------
Endpoints for listing, filtering, and managing SOC Notifications.

GET  /notifications               – Paginated list of notifications
POST /notifications/mark-read     – Mark specific or all notifications as read
GET  /notifications/stats         – Overview metrics (unread, critical counts)
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel

from soar.notifications import (
    get_all_notifications,
    mark_notifications_as_read,
    delete_notification,
    clear_all_notifications,
    get_notification_stats,
    SOCNotification,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


class MarkReadRequest(BaseModel):
    notification_ids: Optional[List[str]] = None # None means mark all as read


class NotificationsResponse(BaseModel):
    total: int
    unread_count: int
    notifications: List[SOCNotification]


@router.get("", response_model=NotificationsResponse, summary="Get all SOC notifications")
def list_notifications(
    severity: Optional[str] = Query(default=None, description="Filter by CRITICAL, HIGH, MEDIUM, LOW"),
    unread_only: bool = Query(default=False, description="Filter to only unread notifications"),
    search: Optional[str] = Query(default=None, description="Search in title, playbook, or target asset"),
):
    all_notifs = get_all_notifications()
    filtered = all_notifs

    if severity:
        filtered = [n for n in filtered if n.severity.upper() == severity.upper()]
    if unread_only:
        filtered = [n for n in filtered if not n.read]
    if search:
        s = search.lower()
        filtered = [
            n for n in filtered
            if s in n.title.lower() or s in n.playbook_name.lower() or s in n.target_asset.lower() or s in str(n.incident_id)
        ]

    stats = get_notification_stats()
    return NotificationsResponse(
        total=len(filtered),
        unread_count=stats["unread"],
        notifications=filtered,
    )


@router.get("/stats", summary="Get notification metrics")
def get_stats():
    return get_notification_stats()


@router.post("/mark-read", summary="Mark notifications as read")
def mark_read(body: MarkReadRequest):
    updated = mark_notifications_as_read(body.notification_ids)
    stats = get_notification_stats()
    return {"status": "success", "updated_count": updated, "unread_remaining": stats["unread"]}


@router.delete("/{notification_id}", summary="Delete a specific notification")
def delete_single_notification(notification_id: str):
    removed = delete_notification(notification_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"status": "success", "deleted_id": notification_id}


@router.delete("", summary="Clear all notifications")
def clear_all():
    count = clear_all_notifications()
    return {"status": "success", "cleared_count": count}

