from fastapi import FastAPI
from app.apis import routers, websocket

app = FastAPI(title="Pharmacy Stock-In Backend")

app.include_router(routers.router)
app.include_router(websocket.router)
