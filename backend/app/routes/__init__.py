"""
API routes package for Qualix platform.

This module provides route registration functionality and imports all
route modules for the FastAPI application.
"""

from fastapi import APIRouter
from . import (
    auth_api,
    dashboard,
    users_api,
    mongodb_users_api,
    mongodb_test_cases_api,
    mongodb_ai_api,
    user_stories_api,
    access_requests_api,
    admin_system,
    admin_tenants,
    admin_dashboard,
    tenant_users_api,
    settings_api,
    generation_jobs_api,
    search_api,
    audit_api,
    projects_simple
)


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
    app.include_router(mongodb_users_api.router)
    app.include_router(mongodb_test_cases_api.router)
    app.include_router(mongodb_ai_api.router)
    app.include_router(user_stories_api.router)
    app.include_router(access_requests_api.router)
    app.include_router(admin_system.router)
    app.include_router(admin_tenants.router)
    app.include_router(admin_dashboard.router)
    app.include_router(auth_api.router)
    app.include_router(tenant_users_api.router)
    app.include_router(settings_api.router)
    app.include_router(generation_jobs_api.router)
    app.include_router(search_api.router)
    app.include_router(audit_api.router)
    app.include_router(projects_simple.router)
    
    # Include the main API router in the app
    app.include_router(api_router)