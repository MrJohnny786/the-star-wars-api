"""Custom exceptions for the Star Wars API"""

from typing import Any, Dict, Optional


class StarWarsAPIException(Exception):
    """Base exception for Star Wars API"""
    
    def __init__(
        self, 
        message: str, 
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class ExternalAPIException(StarWarsAPIException):
    """Exception raised when external SWAPI calls fail"""
    
    def __init__(self, message: str = "External API request failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=503, details=details)


class DatabaseException(StarWarsAPIException):
    """Exception raised when database operations fail"""
    
    def __init__(self, message: str = "Database operation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, details=details)


class ValidationException(StarWarsAPIException):
    """Exception raised when request validation fails"""
    
    def __init__(self, message: str = "Request validation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=400, details=details)


class ResourceNotFoundException(StarWarsAPIException):
    """Exception raised when a requested resource is not found"""
    
    def __init__(self, message: str = "Resource not found", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=404, details=details)


class RateLimitException(StarWarsAPIException):
    """Exception raised when rate limits are exceeded"""
    
    def __init__(self, message: str = "Rate limit exceeded", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=429, details=details)


class AuthorizationException(StarWarsAPIException):
    """Exception raised when authorization fails"""
    
    def __init__(self, message: str = "Authorization failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=401, details=details)