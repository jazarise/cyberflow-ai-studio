from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from .api import jobs
from .websocket.manager import manager, mock_event_generator
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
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

app.include_router(jobs.router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up CyberFlow Dashboard API...")
    # Start the mock event generator for WebSockets
    asyncio.create_task(mock_event_generator())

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
