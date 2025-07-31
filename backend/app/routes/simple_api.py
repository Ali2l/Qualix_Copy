"""Simple API routes without complex queries."""

from typing import Optional
from fastapi import APIRouter, Request, Query
from ..services.simple_data_service import SimpleDataService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/simple", tags=["simple"])


@router.get("/projects")
async def get_projects(
    request: Request,
    limit: int = Query(50, ge=1, le=100)
):
    """Get projects for the current tenant."""
    user = get_current_user(request)
    service = SimpleDataService()
    
    projects = await service.get_projects(user["tenant_id"], limit)
    
    return {
        "data": projects,
        "total": len(projects)
    }


@router.get("/user-stories")
async def get_user_stories(
    request: Request,
    project_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100)
):
    """Get user stories for the current tenant."""
    user = get_current_user(request)
    service = SimpleDataService()
    
    stories = await service.get_user_stories(user["tenant_id"], project_id, limit)
    
    return {
        "data": stories,
        "total": len(stories)
    }


@router.get("/requests")
async def get_requests(
    request: Request,
    limit: int = Query(50, ge=1, le=100)
):
    """Get requests for the current tenant."""
    user = get_current_user(request)
    service = SimpleDataService()
    
    requests = await service.get_requests(user["tenant_id"], limit)
    
    return {
        "data": requests,
        "total": len(requests)
    }


@router.get("/dashboard/stats")
async def get_dashboard_stats(request: Request):
    """Get dashboard statistics."""
    user = get_current_user(request)
    service = SimpleDataService()
    
    return await service.get_dashboard_stats(user["tenant_id"])