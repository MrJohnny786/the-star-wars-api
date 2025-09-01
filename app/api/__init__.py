from fastapi import APIRouter

from app.api import ping
from app.api.v1 import api_v1_router

api_router = APIRouter(prefix="/api")

api_router.include_router(ping.router)
api_router.include_router(api_v1_router)