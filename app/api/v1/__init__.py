from fastapi import APIRouter
from .starwars import router as starwars_router

api_v1_router = APIRouter(prefix="/v1")
api_v1_router.include_router(starwars_router)

__all__ = ["api_v1_router"]