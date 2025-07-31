"""
API routes package for Qualix platform.

This module provides route registration functionality and imports all
route modules for the FastAPI application.
"""

from fastapi import APIRouter
from . import projects, user_stories, test_cases, ai, admin, dashboard, user_stories_api, requests_api, projects_simple, simple_api, test_api, mock_api


def register_routes(app) -> None:
    """
    Register all API routes with the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    # Create main API router with /api prefix
    api_router = APIRouter(prefix="/api/v1")
    
    # Register individual route modules
    api_router.include_router(
        projects.router,
        prefix="/projects",
        tags=["Projects"]
    )
    
    api_router.include_router(
        user_stories.router,
        prefix="/user-stories",
        tags=["User Stories"]
    )
    
    api_router.include_router(
        test_cases.router,
        prefix="/test-cases",
        tags=["Test Cases"]
    )
    
    api_router.include_router(
        ai.router,
        prefix="/ai",
        tags=["AI Services"]
    )
    
    api_router.include_router(
        admin.router,
        prefix="/admin",
        tags=["Admin"]
    )
    
    # Register new API routes
    app.include_router(dashboard.router)
    app.include_router(user_stories_api.router)
    app.include_router(requests_api.router)
    app.include_router(projects_simple.router)
    app.include_router(simple_api.router)
    app.include_router(test_api.router)
    app.include_router(mock_api.router)
    
    # Include the main API router in the app
    app.include_router(api_router)