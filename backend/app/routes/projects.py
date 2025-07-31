"""
Project management API routes.

This module handles CRUD operations for projects including creation,
retrieval, updating, and deletion with proper tenant isolation.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, Request, status
from fastapi.responses import JSONResponse
from typing import List, Optional
from datetime import datetime
import logging

from ..models.project import (
    ProjectCreate, 
    ProjectUpdate, 
    ProjectResponse, 
    ProjectListResponse,
    ProjectArchiveResponse
)
from ..services.project_service import ProjectService
from ..middleware.auth_middleware import get_current_user
from ..middleware.tenant_middleware import get_tenant_context
from ..middleware.authorization import (
    require_project_permission,
    get_user_context,
    log_authorization_event
)

# Create router instance
router = APIRouter()

# Initialize logger
logger = logging.getLogger(__name__)

# Initialize project service (will be overridden in tests)
project_service = ProjectService()


@router.get("/", summary="List all projects", response_model=ProjectListResponse)
@require_project_permission("read")
async def list_projects(
    request: Request,
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    limit: int = Query(10, ge=1, le=100, description="Items per page (1-100)"),
    status: Optional[str] = Query(None, description="Filter by status (active, draft, archived)"),
    search: Optional[str] = Query(None, description="Search in name and description"),
    sortBy: Optional[str] = Query("created_at", description="Sort field (name, created_at, updated_at, priority)"),
    sortOrder: Optional[str] = Query("desc", description="Sort order (asc, desc)")
):
    """
    Retrieve all projects for the authenticated user's tenant.
    
    This endpoint returns a paginated list of projects with filtering capabilities.
    Projects are automatically filtered by tenant to ensure proper isolation.
    
    Args:
        request: FastAPI request object (contains user and tenant context)
        page: Page number for pagination (1-based)
        limit: Number of items per page (1-100)
        status: Optional status filter (active, draft, archived)
        search: Optional search query for project name/description
    
    Returns:
        ProjectListResponse: Paginated list of projects with metadata
        
    Raises:
        HTTPException: 401 if user is not authenticated
        HTTPException: 403 if tenant context is missing
        HTTPException: 422 if query parameters are invalid
        HTTPException: 500 if there's a server error
    """
    try:
        # Extract user and tenant context using authorization helper
        user_context = get_user_context(request)
        tenant_id = user_context["tenant_id"]
        user_id = user_context["user_id"]
        user_role = user_context["user_role"]
        
        logger.info(f"Listing projects for tenant {tenant_id}, user {user_id}, page {page}, limit {limit}")
        
        # Log authorization event
        log_authorization_event(
            user_id=user_id,
            user_role=user_role,
            action="read",
            resource_type="project",
            tenant_id=tenant_id,
            success=True
        )
        
        # Calculate offset for pagination
        offset = (page - 1) * limit
        
        # Call project service to get projects
        projects = await project_service.list_projects(
            tenant_id=tenant_id,
            limit=limit,
            offset=offset,
            status_filter=status,
            search_query=search,
            sort_by=sortBy,
            sort_order=sortOrder
        )
        
        # For pagination metadata, we need to get total count
        # Note: This is a simplified approach. In production, you might want to optimize this
        # by getting the count in a separate query or using cursor-based pagination
        all_projects = await project_service.list_projects(
            tenant_id=tenant_id,
            limit=1000,  # Large limit to get all projects for count
            offset=0,
            status_filter=status,
            search_query=search,
            sort_by=sortBy,
            sort_order=sortOrder
        )
        total = len(all_projects)
        
        # Calculate pagination metadata
        total_pages = (total + limit - 1) // limit  # Ceiling division
        has_next = page < total_pages
        has_previous = page > 1
        
        # Create response
        response = ProjectListResponse(
            projects=projects,
            total=total,
            page=page,
            page_size=limit,
            has_next=has_next,
            has_previous=has_previous,
            total_pages=total_pages
        )
        
        logger.info(f"Successfully retrieved {len(projects)} projects for tenant {tenant_id}")
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth/tenant errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error listing projects: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve projects"
        )


@router.post("/", summary="Create a new project", response_model=ProjectResponse, status_code=201)
@require_project_permission("create")
async def create_project(
    request: Request,
    project_data: ProjectCreate
):
    """
    Create a new project within the authenticated user's tenant.
    
    This endpoint creates a new project with proper tenant isolation and metadata.
    The project will be automatically associated with the authenticated user's tenant.
    
    Args:
        request: FastAPI request object (contains user and tenant context)
        project_data: Validated project creation data
    
    Returns:
        ProjectResponse: Created project data with ID and metadata
        
    Raises:
        HTTPException: 401 if user is not authenticated
        HTTPException: 403 if user lacks project creation permissions
        HTTPException: 422 if request data is invalid
        HTTPException: 500 if there's a server error
    """
    try:
        # Extract user and tenant context using authorization helper
        user_context = get_user_context(request)
        tenant_id = user_context["tenant_id"]
        user_id = user_context["user_id"]
        user_role = user_context["user_role"]
        
        logger.info(f"Creating project for tenant {tenant_id}, user {user_id}")
        
        # Call project service to create the project
        created_project = await project_service.create_project(
            project_data=project_data,
            tenant_id=tenant_id,
            user_id=user_id
        )
        
        # Log authorization event
        log_authorization_event(
            user_id=user_id,
            user_role=user_role,
            action="create",
            resource_type="project",
            resource_id=created_project.id,
            tenant_id=tenant_id,
            success=True
        )
        
        logger.info(f"Successfully created project {created_project.id} for tenant {tenant_id}")
        
        return created_project
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth/validation errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project"
        )


@router.get("/{project_id}", summary="Get project by ID", response_model=ProjectResponse)
@require_project_permission("read")
async def get_project(
    request: Request,
    project_id: str
):
    """
    Retrieve a specific project by ID with tenant isolation.
    
    This endpoint returns project details for the specified ID, but only if the project
    belongs to the authenticated user's tenant. Cross-tenant access is prevented.
    
    Args:
        request: FastAPI request object (contains user and tenant context)
        project_id: Unique identifier for the project
        
    Returns:
        ProjectResponse: Project details if found and accessible
        
    Raises:
        HTTPException: 401 if user is not authenticated
        HTTPException: 403 if tenant context is missing
        HTTPException: 404 if project is not found or belongs to different tenant
        HTTPException: 500 if there's a server error
    """
    try:
        # Extract user and tenant context using authorization helper
        user_context = get_user_context(request)
        tenant_id = user_context["tenant_id"]
        user_id = user_context["user_id"]
        user_role = user_context["user_role"]
        
        logger.info(f"Retrieving project {project_id} for tenant {tenant_id}, user {user_id}")
        
        # Validate project_id format (basic validation)
        if not project_id or not project_id.strip():
            logger.warning(f"Invalid project ID provided: {project_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Call project service to get the project
        project = await project_service.get_project(
            project_id=project_id.strip(),
            tenant_id=tenant_id
        )
        
        # If project is None, it either doesn't exist or belongs to different tenant
        # Return 404 in both cases to prevent information disclosure
        if project is None:
            logger.info(f"Project {project_id} not found or not accessible for tenant {tenant_id}")
            
            # Log failed authorization event
            log_authorization_event(
                user_id=user_id,
                user_role=user_role,
                action="read",
                resource_type="project",
                resource_id=project_id,
                tenant_id=tenant_id,
                success=False,
                reason="Project not found or cross-tenant access"
            )
            
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Log successful authorization event
        log_authorization_event(
            user_id=user_id,
            user_role=user_role,
            action="read",
            resource_type="project",
            resource_id=project_id,
            tenant_id=tenant_id,
            success=True
        )
        
        logger.info(f"Successfully retrieved project {project_id} for tenant {tenant_id}")
        
        return project
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth/not found errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error retrieving project {project_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve project"
        )


@router.put("/{project_id}", summary="Update project", response_model=ProjectResponse)
@require_project_permission("update")
async def update_project(
    request: Request,
    project_id: str,
    project_data: ProjectUpdate
):
    """
    Update an existing project with authorization checks.
    
    This endpoint allows partial updates to project fields. Only users with appropriate
    permissions can update projects, and updates are restricted to the user's tenant.
    
    Args:
        request: FastAPI request object (contains user and tenant context)
        project_id: Unique identifier for the project to update
        project_data: Validated project update data (partial updates supported)
        
    Returns:
        ProjectResponse: Updated project data
        
    Raises:
        HTTPException: 401 if user is not authenticated
        HTTPException: 403 if user lacks update permissions
        HTTPException: 404 if project is not found or belongs to different tenant
        HTTPException: 422 if update data is invalid
        HTTPException: 500 if there's a server error
    """
    try:
        # Extract user and tenant context using authorization helper
        user_context = get_user_context(request)
        tenant_id = user_context["tenant_id"]
        user_id = user_context["user_id"]
        user_role = user_context["user_role"]
        
        logger.info(f"Updating project {project_id} for tenant {tenant_id}, user {user_id}")
        
        # Validate project_id format (basic validation)
        if not project_id or not project_id.strip():
            logger.warning(f"Invalid project ID provided: {project_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Call project service to update the project
        updated_project = await project_service.update_project(
            project_id=project_id.strip(),
            update_data=project_data,
            tenant_id=tenant_id,
            user_id=user_id
        )
        
        # If updated_project is None, it either doesn't exist or belongs to different tenant
        # Return 404 in both cases to prevent information disclosure
        if updated_project is None:
            logger.info(f"Project {project_id} not found or not accessible for tenant {tenant_id}")
            
            # Log failed authorization event
            log_authorization_event(
                user_id=user_id,
                user_role=user_role,
                action="update",
                resource_type="project",
                resource_id=project_id,
                tenant_id=tenant_id,
                success=False,
                reason="Project not found or cross-tenant access"
            )
            
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Log successful authorization event
        log_authorization_event(
            user_id=user_id,
            user_role=user_role,
            action="update",
            resource_type="project",
            resource_id=project_id,
            tenant_id=tenant_id,
            success=True
        )
        
        logger.info(f"Successfully updated project {project_id} for tenant {tenant_id}")
        
        return updated_project
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth/validation/not found errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating project {project_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update project"
        )


@router.delete("/{project_id}", summary="Archive project (soft delete)", status_code=204)
@require_project_permission("delete")
async def delete_project(
    request: Request,
    project_id: str
):
    """
    Archive a project using soft deletion with authorization checks.
    
    This endpoint performs a soft delete by updating the project status to "archived"
    rather than physically deleting the data. Only users with appropriate permissions
    can archive projects, and the operation is restricted to the user's tenant.
    
    Args:
        request: FastAPI request object (contains user and tenant context)
        project_id: Unique identifier for the project to archive
        
    Returns:
        204 No Content on successful archiving
        
    Raises:
        HTTPException: 401 if user is not authenticated
        HTTPException: 403 if user lacks delete permissions
        HTTPException: 404 if project is not found or belongs to different tenant
        HTTPException: 500 if there's a server error
    """
    try:
        # Extract user and tenant context using authorization helper
        user_context = get_user_context(request)
        tenant_id = user_context["tenant_id"]
        user_id = user_context["user_id"]
        user_role = user_context["user_role"]
        
        logger.info(f"Archiving project {project_id} for tenant {tenant_id}, user {user_id}")
        
        # Validate project_id format (basic validation)
        if not project_id or not project_id.strip():
            logger.warning(f"Invalid project ID provided: {project_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Call project service to archive the project
        archive_result = await project_service.archive_project(
            project_id=project_id.strip(),
            tenant_id=tenant_id,
            user_id=user_id
        )
        
        # If archive_result is None, it either doesn't exist or belongs to different tenant
        # Return 404 in both cases to prevent information disclosure
        if archive_result is None:
            logger.info(f"Project {project_id} not found or not accessible for tenant {tenant_id}")
            
            # Log failed authorization event
            log_authorization_event(
                user_id=user_id,
                user_role=user_role,
                action="delete",
                resource_type="project",
                resource_id=project_id,
                tenant_id=tenant_id,
                success=False,
                reason="Project not found or cross-tenant access"
            )
            
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Log successful authorization event
        log_authorization_event(
            user_id=user_id,
            user_role=user_role,
            action="delete",
            resource_type="project",
            resource_id=project_id,
            tenant_id=tenant_id,
            success=True
        )
        
        logger.info(f"Successfully archived project {project_id} for tenant {tenant_id}")
        
        # Return 204 No Content for successful deletion/archiving
        return JSONResponse(
            status_code=204,
            content=None
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth/not found errors)
        raise
    except Exception as e:
        logger.error(f"Unexpected error archiving project {project_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to archive project"
        )