from fastapi import APIRouter, WebSocket, Depends, WebSocketDisconnect, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.db import get_db
from app.core.security import get_user_context
from app.services.websocket_manager import manager

router = APIRouter()


@router.websocket("/ws/notifications/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
    except Exception as exc:  # noqa: BLE001
        manager.disconnect(user_id, websocket)
        raise exc
