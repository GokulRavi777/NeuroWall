"""
WebSocket routes for real-time alerts
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket import websocket_manager

router = APIRouter()


@router.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """WebSocket endpoint for real-time alerts"""
    await websocket_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            # Echo back or handle client messages
            await websocket.send_json({"type": "pong", "message": "connected"})
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)

