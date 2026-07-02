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

    def sync_broadcast(self, message: str, loop: asyncio.AbstractEventLoop):
        asyncio.run_coroutine_threadsafe(self.broadcast(message), loop)

manager = ConnectionManager()

def subscribe_to_event_bus(loop: asyncio.AbstractEventLoop):
    import json
    from src.workflow.events import event_bus, EventType, Event
    
    def on_job_update(event: Event):
        # We broadcast the job ID and new state
        progress = 50
        if event.event_type == EventType.JOB_CREATED: progress = 10
        elif event.event_type == EventType.SCRIPT_GENERATED: progress = 30
        elif event.event_type == EventType.QA_COMPLETED: progress = 40
        elif event.event_type == EventType.VISUAL_PLAN_READY: progress = 50
        elif event.event_type == EventType.VIDEO_RENDERED: progress = 80
        elif event.event_type == EventType.REVIEW_APPROVED: progress = 90
        elif event.event_type == EventType.PUBLISH_SUCCEEDED: progress = 95
        elif event.event_type == EventType.WORKFLOW_COMPLETED: progress = 100
        
        msg = json.dumps({"event": "JOB_UPDATE", "data": {"id": event.job_id, "progress": progress}})
        manager.sync_broadcast(msg, loop)
        
    for evt_type in EventType:
        event_bus.subscribe(evt_type, on_job_update)
