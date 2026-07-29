"""
WebSocket endpoint for real-time dashboard updates.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from jose import JWTError

from backend.core.security import decode_token
from backend.core.websocket_manager import ws_manager

router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    channel: str = Query("events"),
):
    """
    WebSocket endpoint for real-time dashboard updates.
    Validates JWT token from query param (since WS can't easily send Auth headers).
    """
    try:
        # 1. Validate Token
        payload = decode_token(token)
        workspace_id = payload.get("workspace_id")
        
        if not workspace_id:
            await websocket.close(code=1008)  # Policy Violation
            return
            
        # 2. Accept and register connection
        await ws_manager.connect(websocket, workspace_id, channel)
        logger.info(f"WS Client connected to {workspace_id}/{channel}")
        
        # 3. Keep connection alive and handle client messages
        try:
            while True:
                # We mostly just push data, but clients might send ping/pong
                data = await websocket.receive_text()
                if data == "ping":
                    await websocket.send_text("pong")
                    
        except WebSocketDisconnect:
            ws_manager.disconnect(websocket, workspace_id, channel)
            logger.info(f"WS Client disconnected from {workspace_id}/{channel}")
            
    except JWTError:
        # Invalid token
        await websocket.close(code=1008)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if not websocket.client_state.name == "DISCONNECTED":
            await websocket.close(code=1011)  # Internal Error
