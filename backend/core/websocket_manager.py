"""
WebSocket connection manager — handles broadcasting real-time events,
alerts, and metric updates to connected clients.
"""

from __future__ import annotations

import json
from typing import Any

from fastapi import WebSocket


class ConnectionManager:
    """Manages WebSocket connections per workspace and channel."""

    def __init__(self):
        # {workspace_id: {channel: [websocket, ...]}}
        self._connections: dict[str, dict[str, list[WebSocket]]] = {}

    async def connect(
        self, websocket: WebSocket, workspace_id: str, channel: str = "events"
    ):
        await websocket.accept()
        if workspace_id not in self._connections:
            self._connections[workspace_id] = {}
        if channel not in self._connections[workspace_id]:
            self._connections[workspace_id][channel] = []
        self._connections[workspace_id][channel].append(websocket)

    def disconnect(
        self, websocket: WebSocket, workspace_id: str, channel: str = "events"
    ):
        try:
            self._connections[workspace_id][channel].remove(websocket)
            # Clean up empty structures
            if not self._connections[workspace_id][channel]:
                del self._connections[workspace_id][channel]
            if not self._connections[workspace_id]:
                del self._connections[workspace_id]
        except (KeyError, ValueError):
            pass

    async def broadcast(
        self, workspace_id: str, channel: str, data: dict[str, Any]
    ):
        """Send a JSON message to all clients on a workspace+channel."""
        connections = (
            self._connections
            .get(workspace_id, {})
            .get(channel, [])
        )
        dead = []
        for ws in connections:
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(ws)
        # Remove dead connections
        for ws in dead:
            self.disconnect(ws, workspace_id, channel)

    async def broadcast_event(self, workspace_id: str, event_data: dict):
        """Broadcast a new event to the events channel."""
        await self.broadcast(workspace_id, "events", {
            "type": "new_event",
            "data": event_data,
        })

    async def broadcast_alert(self, workspace_id: str, alert_data: dict):
        """Broadcast a new alert to the alerts channel."""
        await self.broadcast(workspace_id, "alerts", {
            "type": "new_alert",
            "data": alert_data,
        })

    async def broadcast_metrics(self, workspace_id: str, metrics_data: dict):
        """Broadcast updated metrics to the metrics channel."""
        await self.broadcast(workspace_id, "metrics", {
            "type": "metrics_update",
            "data": metrics_data,
        })

    @property
    def active_connections_count(self) -> int:
        count = 0
        for workspace in self._connections.values():
            for channel in workspace.values():
                count += len(channel)
        return count


# Singleton instance used across the app
ws_manager = ConnectionManager()
