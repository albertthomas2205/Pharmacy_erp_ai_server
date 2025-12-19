import json
import asyncio
import redis.asyncio as redis
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.websocket import manager
from app.core.config import REDIS_URL

router = APIRouter()

# @router.websocket("/ws/{process_id}")
# async def websocket_endpoint(websocket: WebSocket, process_id: str):
#     print("🔌 WS CONNECTED:", process_id)
#     await manager.connect(process_id, websocket)

#     redis_client = redis.from_url(REDIS_URL)
#     pubsub = redis_client.pubsub()

#     channel = f"ws:{process_id}"
#     await pubsub.subscribe(channel)
#     print("📡 SUBSCRIBED TO REDIS CHANNEL:", channel)

#     try:
#         while True:
#             message = await pubsub.get_message(
#                 ignore_subscribe_messages=True,
#                 timeout=1.0
#             )

#             if message is None:
#                 await asyncio.sleep(0.05)
#                 continue
            

#             payload = json.loads(message["data"])
#             print("📥 REDIS → FASTAPI:", payload)

#             await manager.broadcast(process_id, payload)

#     except WebSocketDisconnect:
#         print("❌ WS DISCONNECTED")

#     except Exception as e:
#         print("⚠️ WS ERROR:", e)

#     finally:
#         await pubsub.unsubscribe(channel)
#         await pubsub.close()
#         await manager.disconnect(process_id, websocket)
#         print("🧹 WS CLEANUP DONE")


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