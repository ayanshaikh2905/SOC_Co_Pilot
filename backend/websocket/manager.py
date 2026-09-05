"""
websocket/manager.py
---------------------
WebSocket Connection Manager — singleton broadcast hub.

Usage:
    from websocket.manager import ws_manager
    await ws_manager.broadcast_json({"type": "NEW_ALERT", ...})
"""

import asyncio
import logging
from typing import List
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages all active WebSocket connections and provides broadcast utilities."""

    def __init__(self):
        self._connections: List[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, ws: WebSocket) -> None:
        """Accept and register a new WebSocket connection."""
        await ws.accept()
        async with self._lock:
            self._connections.append(ws)
        logger.info(f"[WS] Client connected. Total: {len(self._connections)}")

    async def disconnect(self, ws: WebSocket) -> None:
        """Remove a WebSocket connection."""
        async with self._lock:
            if ws in self._connections:
                self._connections.remove(ws)
        logger.info(f"[WS] Client disconnected. Total: {len(self._connections)}")

    async def broadcast_json(self, message: dict) -> None:
        """Send a JSON message to all connected clients."""
        if not self._connections:
            return
        dead: List[WebSocket] = []
        for ws in list(self._connections):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(ws)

    def broadcast_sync(self, message: dict) -> None:
        """
        Thread-safe broadcast from synchronous code (e.g. the log generator).
        Schedules the coroutine on the running event loop.
        """
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self.broadcast_json(message))
        except RuntimeError:
            # No running loop — skip (happens during startup before server is ready)
            pass

    @property
    def connection_count(self) -> int:
        return len(self._connections)


# ── Singleton ─────────────────────────────────────────────────────────────────
ws_manager = ConnectionManager()
