from typing import Dict, Set
from fastapi import WebSocket
from app.core.logging import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        logger.info("User %s connected via WebSocket", user_id)

    def disconnect(self, user_id: str, websocket: WebSocket):
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        logger.info("User %s disconnected from WebSocket", user_id)

    async def broadcast_to_user(self, user_id: str, data: dict):
        if user_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(data)
                except Exception as exc:  # noqa: BLE001
                    logger.error("Failed to send message to user %s: %s", user_id, exc)
                    disconnected.add(connection)
            for conn in disconnected:
                self.active_connections[user_id].discard(conn)


manager = ConnectionManager()
