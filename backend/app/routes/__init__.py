"""
API routes package for Qualix platform.

This module provides route registration functionality and imports all
route modules for the FastAPI application.
"""

from fastapi import APIRouter
from . import (
    dashboard,
    projects_simple,
    user_stories_api,
    admin_dashboard,
    admin_tenants,
    auth_api,
    generation_jobs_api,
    dropdown_options_api,
    mongodb_ai_api,
    mongodb_users_api,
    project_memory_api,
    access_requests_api,
    permissions_api
    # Other routes temporarily disabled to fix import issues
)
from ..api import jira_integration, gitlab_integration, asana_integration, notion_integration, azure_devops_integration, github_integration, ai_providers_integration


def register_routes(app) -> None:
    """
    Register all API routes with the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    # Create main API router with /api prefix
    api_router = APIRouter(prefix="/api/v1")
    
    # Register essential routes only for testing
    app.include_router(dashboard.router)
    app.include_router(projects_simple.router)
    app.include_router(user_stories_api.router)
    app.include_router(admin_dashboard.router)
    app.include_router(admin_tenants.router)
    app.include_router(auth_api.router)
    app.include_router(generation_jobs_api.router)
    app.include_router(dropdown_options_api.router)
    app.include_router(mongodb_ai_api.router)
    app.include_router(mongodb_users_api.router)  # Users management API
    app.include_router(project_memory_api.router)  # New AI memory API
    # Public access request endpoints (tenant-aware)
    app.include_router(access_requests_api.router)
    app.include_router(permissions_api.router)  # User permissions management API
    app.include_router(jira_integration.router)
    app.include_router(gitlab_integration.router)
    app.include_router(asana_integration.router)
    app.include_router(notion_integration.router)
    app.include_router(azure_devops_integration.router)
    app.include_router(github_integration.router)
    app.include_router(ai_providers_integration.router)
    
    # Include the main API router in the app
    app.include_router(api_router)