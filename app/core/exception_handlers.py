"""Global exception handlers for the Star Wars API"""

import logging
from typing import Union
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import aiohttp

from app.core.exceptions import StarWarsAPIException
from app.schemas.starwars import ErrorResponse

logger = logging.getLogger(__name__)


async def starwars_api_exception_handler(request: Request, exc: StarWarsAPIException) -> JSONResponse:
    """Handle custom StarWarsAPIException"""
    logger.error(f"StarWarsAPIException: {exc.message} - Details: {exc.details}")
    
    error_response = ErrorResponse(
        error=exc.__class__.__name__,
        message=exc.message,
        details=exc.details if exc.details else None
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict(exclude_none=True)
    )


async def http_exception_handler(request: Request, exc: Union[HTTPException, StarletteHTTPException]) -> JSONResponse:
    """Handle FastAPI HTTPException and Starlette HTTPException"""
    logger.error(f"HTTPException: {exc.detail}")
    
    error_response = ErrorResponse(
        error="HTTPException",
        message=str(exc.detail)
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict(exclude_none=True)
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle request validation errors"""
    logger.error(f"ValidationError: {exc.errors()}")
    
    error_response = ErrorResponse(
        error="ValidationError",
        message="Request validation failed",
        details={"errors": exc.errors()}
    )
    
    return JSONResponse(
        status_code=422,
        content=error_response.dict(exclude_none=True)
    )


async def aiohttp_client_exception_handler(request: Request, exc: aiohttp.ClientError) -> JSONResponse:
    """Handle aiohttp client errors (external API failures)"""
    logger.error(f"External API error: {exc}")
    
    error_response = ErrorResponse(
        error="ExternalAPIError",
        message="External API request failed",
        details={"original_error": str(exc)}
    )
    
    return JSONResponse(
        status_code=503,
        content=error_response.dict(exclude_none=True)
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all other unhandled exceptions"""
    logger.exception(f"Unhandled exception: {exc}")
    
    error_response = ErrorResponse(
        error="InternalServerError",
        message="An unexpected error occurred"
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response.dict(exclude_none=True)
    )