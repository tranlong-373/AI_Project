from fastapi import APIRouter

from app.api.chat import router as chat_router
from app.api.config import router as config_router
from app.api.health import router as health_router
from app.api.sessions import router as sessions_router
from app.api.websocket import router as websocket_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(config_router)
api_router.include_router(chat_router)
api_router.include_router(sessions_router)
api_router.include_router(websocket_router)
