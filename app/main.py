from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.apis import routers, websocket

app = FastAPI(title="Pharmacy Stock-In Backend")

# -------------------------------
# CORS Middleware (Browser Access)
# -------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # 🔴 change to specific domains in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Trusted Host Middleware
# -------------------------------
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=[
        "localhost",
        "127.0.0.1",
        "192.168.1.41",   # 🔥 your LAN IP
        "*"               # 🔴 remove in production
    ],
)

# -------------------------------
# Routers
# -------------------------------
app.include_router(routers.router)
app.include_router(websocket.router)
