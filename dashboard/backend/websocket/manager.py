from fastapi import WebSocket
from typing import List
import logging
import asyncio

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Failed to send to websocket: {e}")

manager = ConnectionManager()

# Background task to simulate live updates
async def mock_event_generator():
    progress = 45
    while True:
        await asyncio.sleep(2)
        progress = min(100, progress + 5)
        await manager.broadcast(f'{{"event": "JOB_UPDATE", "data": {{"id": "job_01", "progress": {progress}}}}}')
