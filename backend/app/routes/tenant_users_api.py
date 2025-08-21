"""
Tenant User Management API routes.

This module provides REST API endpoints for managing users within tenant databases
with proper RBAC security and data isolation.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, Request, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse

from ..services.tenant_user_service import TenantUserService
from ..models.tenant import (
    CreateTenantUserRequest, UpdateTenantUserRequest, TenantUserResponse,
    InviteUserRequest
)
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_role, require_permission

router = APIRouter(prefix="/api/tenant", tags=["tenant-users"])


@router.get("/{tenant_id}/users", response_model=Dict[str, Any])
async def list_tenant_users(
    tenant_id: str,
    request: Request,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of records to return"),
    role: Optional[str] = Query(None, description="Filter by user role"),
    status: Optional[str] = Query(None, description="Filter by user status"),
    search: Optional[str] = Query(None, description="Search term for name/email"),
    current_user: dict = Depends(get_current_user)
):
    """
    List users in the tenant with pagination and filtering.
    
    Requires: tenant_admin+ role or canViewUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canViewUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view users"
        )
    
    service = TenantUserService()
    result = await service.list_users(
        request=request,
        skip=skip,
        limit=limit,
        role_filter=role,
        status_filter=status,
        search=search
    )
    
    return {
        "success": True,
        "data": result["users"],
        "pagination": {
            "total": result["total"],
            "skip": result["skip"],
            "limit": result["limit"],
            "has_more": result["skip"] + result["limit"] < result["total"]
        }
    }


@router.get("/{tenant_id}/users/{user_id}", response_model=Dict[str, Any])
async def get_tenant_user(
    tenant_id: str,
    user_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Get a specific user by ID.
    
    Requires: tenant_admin+ role or canViewUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canViewUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view user"
        )
    
    service = TenantUserService()
    user = await service.get_user_by_id(request, user_id)
    
    return {
        "success": True,
        "data": user
    }


@router.post("/{tenant_id}/users", response_model=Dict[str, Any])
async def create_tenant_user(
    tenant_id: str,
    user_data: CreateTenantUserRequest,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new user in the tenant.
    
    Requires: tenant_admin+ role or canCreateUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canCreateUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to create users"
        )
    
    service = TenantUserService()
    user = await service.create_user(request, user_data)
    
    return {
        "success": True,
        "data": user,
        "message": "User created successfully"
    }


@router.put("/{tenant_id}/users/{user_id}", response_model=Dict[str, Any])
async def update_tenant_user(
    tenant_id: str,
    user_id: str,
    user_data: UpdateTenantUserRequest,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing user.
    
    Requires: tenant_admin+ role or canEditUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canEditUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to edit users"
        )
    
    service = TenantUserService()
    user = await service.update_user(request, user_id, user_data)
    
    return {
        "success": True,
        "data": user,
        "message": "User updated successfully"
    }


@router.delete("/{tenant_id}/users/{user_id}", response_model=Dict[str, Any])
async def delete_tenant_user(
    tenant_id: str,
    user_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete a user (soft delete - change status to inactive).
    
    Requires: tenant_admin+ role or canDeleteUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canDeleteUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete users"
        )
    
    service = TenantUserService()
    result = await service.delete_user(request, user_id)
    
    return {
        "success": True,
        "message": result["message"]
    }


@router.post("/{tenant_id}/users/{user_id}/reset-password", response_model=Dict[str, Any])
async def reset_user_password(
    tenant_id: str,
    user_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Initiate password reset for a user.
    
    Requires: tenant_admin+ role or canEditUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canEditUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to reset user password"
        )
    
    service = TenantUserService()
    result = await service.reset_user_password(request, user_id)
    
    return {
        "success": True,
        "message": result["message"]
    }


@router.put("/{tenant_id}/users/{user_id}/permissions", response_model=Dict[str, Any])
async def update_user_permissions(
    tenant_id: str,
    user_id: str,
    permissions: Dict[str, bool],
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Update user permissions.
    
    Requires: tenant_admin+ role or canManageRoles permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canManageRoles", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to manage user roles and permissions"
        )
    
    service = TenantUserService()
    user = await service.update_user_permissions(request, user_id, permissions)
    
    return {
        "success": True,
        "data": user,
        "message": "User permissions updated successfully"
    }


@router.post("/{tenant_id}/users/invite", response_model=Dict[str, Any])
async def invite_user(
    tenant_id: str,
    invitation_data: InviteUserRequest,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Send an invitation to a new user.
    
    Requires: tenant_admin+ role or canCreateUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canCreateUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to invite users"
        )
    
    # Create user with pending status and send invitation
    user_data = CreateTenantUserRequest(
        name="",  # Will be filled when user accepts invitation
        email=invitation_data.email,
        role=invitation_data.role,
        status="pending",
        send_invitation=True
    )
    
    service = TenantUserService()
    user = await service.create_user(request, user_data)
    
    return {
        "success": True,
        "data": user,
        "message": "Invitation sent successfully"
    }


@router.get("/{tenant_id}/users/stats/summary", response_model=Dict[str, Any])
async def get_user_stats(
    tenant_id: str,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """
    Get user statistics for the tenant.
    
    Requires: tenant_admin+ role or canViewUsers permission
    """
    # Check permissions
    if not (
        current_user.get("role") in ["super_admin", "tenant_admin"] or
        current_user.get("permissions", {}).get("canViewUsers", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view user statistics"
        )
    
    service = TenantUserService()
    
    # Get all users for statistics
    all_users = await service.list_users(request, skip=0, limit=1000)
    users = all_users["users"]
    
    # Calculate statistics
    stats = {
        "total_users": len(users),
        "by_status": {},
        "by_role": {},
        "active_users": 0,
        "pending_users": 0
    }
    
    for user in users:
        # Count by status
        status_key = user.status
        stats["by_status"][status_key] = stats["by_status"].get(status_key, 0) + 1
        
        # Count by role
        role_key = user.role
        stats["by_role"][role_key] = stats["by_role"].get(role_key, 0) + 1
        
        # Count active and pending
        if user.status == "active":
            stats["active_users"] += 1
        elif user.status == "pending":
            stats["pending_users"] += 1
    
    return {
        "success": True,
        "data": stats
    }


# Health check endpoint for tenant user service
@router.get("/{tenant_id}/users/health", response_model=Dict[str, Any])
async def health_check(
    tenant_id: str,
    request: Request
):
    """Health check endpoint for tenant user service."""
    try:
        service = TenantUserService()
        # Try to access the collection to ensure database connectivity
        collection = await service.get_tenant_users_collection(request)
        
        return {
            "success": True,
            "status": "healthy",
            "service": "tenant_user_service",
            "tenant_id": tenant_id
        }
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "success": False,
                "status": "unhealthy",
                "service": "tenant_user_service",
                "error": str(e)
            }
        )
