"""
Simple projects API routes.

This module provides basic project management endpoints for listing
and retrieving project information.
"""

from typing import Optional
from fastapi import APIRouter, Request, Query
from ..services.mongodb_data_service import MongoDBDataService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/projects-simple", tags=["projects-simple"])


@router.get("/")
async def list_projects(
    request: Request,
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List projects with filtering and pagination."""
    user = get_current_user(request)
    service = MongoDBDataService()
    
    # Get projects from the data service
    projects = await service.get_projects(
        request=request,
        limit=limit
    )
    
    # Apply client-side filtering if needed
    filtered_projects = projects
    
    if status and status != 'all':
        filtered_projects = [p for p in filtered_projects if p.get('status') == status]
    
    if search:
        search_lower = search.lower()
        filtered_projects = [
            p for p in filtered_projects 
            if search_lower in p.get('name', '').lower() or 
               search_lower in p.get('description', '').lower()
        ]
    
    # Apply pagination
    total = len(filtered_projects)
    paginated_projects = filtered_projects[offset:offset + limit]
    
    return {
        "data": paginated_projects,
        "total": total,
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
    projects = await service.get_projects(request=request)
    project = next((p for p in projects if p["id"] == project_id), None)
    
    if not project:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return project


@router.post("/")
async def create_project(
    request: Request,
    project_data: dict
):
    """Create a new project."""
    user = get_current_user(request)
    
    # For now, return a placeholder response
    # In a full implementation, this would create the project in MongoDB
    return {
        "id": "new-project-id",
        "message": "Project creation not yet implemented",
        **project_data
    }


@router.put("/{project_id}")
async def update_project(
    project_id: str,
    request: Request,
    project_data: dict
):
    """Update an existing project."""
    user = get_current_user(request)
    
    # For now, return a placeholder response
    # In a full implementation, this would update the project in MongoDB
    return {
        "id": project_id,
        "message": "Project update not yet implemented",
        **project_data
    }


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    request: Request
):
    """Delete a project."""
    user = get_current_user(request)
    
    # For now, return a placeholder response
    # In a full implementation, this would delete the project from MongoDB
    return {
        "message": f"Project {project_id} deletion not yet implemented",
        "deleted_id": project_id
    }