from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from .websocket.manager import manager, subscribe_to_event_bus
import asyncio
import logging

from src.config.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CyberFlow AI Studio Dashboard API",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json"
)

# Configure CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from .api import jobs, content, system, research, repurpose, studio, admin
from .api.v1 import public as api_v1

app.include_router(jobs.router, prefix="/api")
app.include_router(content.router, prefix="/api")
app.include_router(system.router, prefix="/api/system")
app.include_router(research.router, prefix="/api/research")
app.include_router(repurpose.router, prefix="/api/repurpose")
app.include_router(studio.router, prefix="/api/studio")
app.include_router(api_v1.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/admin")


from src.workflow.orchestrator import Orchestrator
from src.workflow.system import SystemOperations

# Global orchestrator instance
orchestrator = Orchestrator()

async def background_scheduler():
    while True:
        try:
            ops = SystemOperations()
            ops.create_backup()
            print("Daily backup completed successfully.")
        except Exception as e:
            print(f"Daily backup failed: {e}")
        # Sleep for 24 hours
        await asyncio.sleep(24 * 60 * 60)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up CyberFlow Dashboard API...")
    
    import os
    import threading
    
    # Start orchestrator
    orchestrator.startup()
    
    # Start scheduler
    asyncio.create_task(background_scheduler())
    
    required_keys = ["GEMINI_API_KEY"]
    missing_keys = [k for k in required_keys if not os.getenv(k) or os.getenv(k) == f"your_{k.lower()}_here"]
    if missing_keys:
        logger.error(f"FATAL: Missing or invalid API keys: {', '.join(missing_keys)}")
        raise RuntimeError(f"Missing required configuration: {', '.join(missing_keys)}")
    
    orchestrator.startup()
    
    # Subscribe to EventBus and pipe events to WebSockets
    loop = asyncio.get_running_loop()
    subscribe_to_event_bus(loop)

@app.get("/")
def read_root():
    return {"status": "CyberFlow API is running"}

@app.websocket("/api/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, wait for client messages if needed
            data = await websocket.receive_text()
            logger.info(f"Received from client: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
