"""
API routes package for Qualix platform.

This module provides route registration functionality and imports all
route modules for the FastAPI application.
"""

from fastapi import APIRouter
from . import dashboard, projects_simple


def register_routes(app) -> None:
    """
    Register all API routes with the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    # Create main API router with /api prefix
    api_router = APIRouter(prefix="/api/v1")
    
    # Register migrated routes only
    app.include_router(dashboard.router)
    app.include_router(projects_simple.router)
    
    # Include the main API router in the app
    app.include_router(api_router)