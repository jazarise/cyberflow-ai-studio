import asyncio
import httpx
import websockets
import json
import time
import os

API_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/api/ws/updates"

async def check_api_health():
    try:
        async with httpx.AsyncClient() as client:
            res = await client.get(f"{API_URL}/api/system/health")
            print("Health check:", res.status_code, res.text)
    except Exception as e:
        print("Health check failed:", e)

async def test_websocket_and_generation(topic):
    print(f"\n--- Testing Topic: {topic} ---")
    start_time = time.time()
    
    # Start WebSocket connection
    ws = await websockets.connect(WS_URL)
    
    # 1. Create content job
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_URL}/api/content", json={
            "topic": topic,
            "difficulty": "Beginner",
            "duration": "10-15 minutes",
            "style": "Professional",
            "language": "English"
        })
        if res.status_code != 201:
            print(f"Failed to create job: {res.text}")
            return
        data = res.json()
        job_id = data["job_id"]
        print(f"Job created: {job_id}")
        
        # Depending on workflow engine, creating a job might not start it immediately. 
        # But we'll listen for events.
        
        print("Waiting for websocket events...")
        try:
            for _ in range(15):
                msg = await asyncio.wait_for(ws.recv(), timeout=5)
                event_data = json.loads(msg)
                print(f"WS Event: {event_data.get('event')} - Data: {event_data.get('data')}")
        except asyncio.TimeoutError:
            print("Finished waiting for events (Timeout)")
    
    await ws.close()
    end_time = time.time()
    print(f"Total time for {topic}: {end_time - start_time:.2f}s")

async def test_dashboard():
    print("\n--- Testing Dashboard Endpoints ---")
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{API_URL}/api/library")
        if res.status_code == 200:
            items = res.json().get("items", [])
            print(f"Library items found: {len(items)}")
            if items:
                print("First item keys:", items[0].keys())
        else:
            print("Failed to load library")

async def main():
    await check_api_health()
    await test_dashboard()
    await test_websocket_and_generation("What is DHCP?")

if __name__ == "__main__":
    asyncio.run(main())
