import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import aiohttp

from app.api import api_router
from app.celery_utils import create_celery
from app.db import init_db
from app.core.config import get_settings
from app.core.exceptions import StarWarsAPIException
from app.core.exception_handlers import (
    starwars_api_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    aiohttp_client_exception_handler,
    generic_exception_handler,
)

log = logging.getLogger("uvicorn")

description = """
Star Wars API

A FastAPI application template with Celery, Redis, and PostgreSQL integration.

Key Features:
- Async API endpoints
- Background task processing with Celery
- Database integration with Tortoise ORM
- Caching with Redis
- Docker containerization
"""


def create_application() -> FastAPI:
    application = FastAPI(
        title="Star Wars API",
        description=description,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    application.add_middleware(GZipMiddleware, minimum_size=1000)

    # Add exception handlers
    application.add_exception_handler(StarWarsAPIException, starwars_api_exception_handler)
    application.add_exception_handler(HTTPException, http_exception_handler)
    application.add_exception_handler(StarletteHTTPException, http_exception_handler)
    application.add_exception_handler(RequestValidationError, validation_exception_handler)
    application.add_exception_handler(aiohttp.ClientError, aiohttp_client_exception_handler)
    application.add_exception_handler(Exception, generic_exception_handler)

    application.celery_app = create_celery()
    application.include_router(api_router)

    static_dir = os.path.join(os.path.dirname(__file__), "static")
    if os.path.exists(static_dir):
        application.mount("/static", StaticFiles(directory=static_dir), name="static")
    
    @application.get("/favicon.ico", include_in_schema=False)
    async def favicon():
        from fastapi.responses import Response
        return Response(status_code=204)

    return application


app = create_application()
celery = app.celery_app


@app.on_event("startup")
async def startup_event():
    log.info("Starting up...")
    init_db(app)


@app.on_event("shutdown")
async def shutdown_event():
    log.info("Shutting down...")