import json
import asyncio
import redis.asyncio as redis
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.websocket import manager
from app.core.config import REDIS_URL

router = APIRouter()

@router.websocket("/ws/global")
async def global_websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    
    redis_inst = redis.from_url(REDIS_URL)
    pubsub = redis_inst.pubsub()
    await pubsub.subscribe("global_process_updates")

    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            
            if message:
                # This payload contains the mandatory process_id
                payload = json.loads(message["data"])
                
                # Send to this specific user
                await websocket.send_json(payload)
            
            await asyncio.sleep(0.01)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    finally:
        await pubsub.unsubscribe("global_process_updates")