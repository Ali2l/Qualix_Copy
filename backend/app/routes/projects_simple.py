"""Simple Projects API routes."""

from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Query
from ..services.mongodb_data_service import MongoDBDataService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/projects-simple", tags=["projects-simple"])


@router.get("/")
async def list_projects(
    request: Request,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None)
):
    """List projects with filtering and pagination."""
    user = get_current_user(request)
    service = MongoDBDataService()
    
    projects = await service.get_projects(
        tenant_id=user.get("tenant_id", "default_tenant"),
        limit=limit
    )
    
    return {
        "data": projects,
        "total": len(projects),
        "limit": limit,
        "offset": offset
    }


@router.get("/{project_id}")
async def get_project(
    project_id: str,
    request: Request
):
    """Get a specific project by ID."""
    user = get_current_user(request)
    service = MongoDBDataService()
    
    # Get all projects and find the specific one
    projects = await service.get_projects(tenant_id=user.get("tenant_id", "default_tenant"))
    project = next((p for p in projects if p["id"] == project_id), None)
    
    if not project:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return project