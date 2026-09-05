"""
backend/tests/test_websocket.py
--------------------------------
Unit tests for WebSocket Connection Manager.
"""

import pytest
from websocket.manager import ConnectionManager


@pytest.mark.asyncio
async def test_websocket_manager():
    manager = ConnectionManager()
    assert manager.connection_count == 0

    # Broadcast test without clients attached shouldn't error out
    await manager.broadcast_json({"type": "test", "data": "hello"})
    assert True
