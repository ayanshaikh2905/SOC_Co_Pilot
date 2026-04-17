"""
api/routers/ws.py
-----------------
WebSocket router for real-time streaming of SOC alerts and metrics.
"""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api.state import connect_websocket, disconnect_websocket

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ws",
    tags=["Real-Time Stream"]
)

@router.websocket("/stream")
async def websocket_stream(websocket: WebSocket):
    """
    WebSocket endpoint for real-time frontend updates. 
    Connects to global state to receive broadcasted events.
    """
    await connect_websocket(websocket)
    try:
        while True:
            # Keep connection alive, we primarily push data from the server
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        await disconnect_websocket(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await disconnect_websocket(websocket)
