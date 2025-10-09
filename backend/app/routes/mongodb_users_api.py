"""Users API routes using MongoDB."""

from fastapi import APIRouter, Request, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from ..services.mongodb_user_service import MongoDBUserService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_permission, require_tenant_context
import logging

logger = logging.getLogger(__name__)

class ApproveUserRequest(BaseModel):
    uid: str
    role: str

class UpdateRoleRequest(BaseModel):
    role: str

class UpdateStatusRequest(BaseModel):
    status: str

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.get("/pending")
@require_permission("USER_READ")
@require_tenant_context
async def get_pending_users(request: Request):
    """Get all users with pending status."""
    user = get_current_user(request)
    service = MongoDBUserService()
    
    pending_users = await service.list_pending_users(request)
    
    return {
        "data": pending_users,
        "total": len(pending_users)
    }

@router.get("/")
@require_permission("USER_READ")
@require_tenant_context
async def get_all_users(request: Request):
    """Get all users."""
    user = get_current_user(request)
    service = MongoDBUserService()
    
    all_users = await service.list_all_users(request)

    # Normalize statuses (legacy 'approved' -> 'active') and filter out tenant_admin
    normalized = []
    for u in all_users:
        role = u.get("role")
        if role == "tenant_admin":
            continue
        status = u.get("status")
        if status == "approved":
            u["status"] = "active"
        normalized.append(u)

    return {
        "data": normalized,
        "total": len(normalized)
    }

@router.post("/approve", status_code=status.HTTP_200_OK)
@require_permission("USER_WRITE")
@require_tenant_context
async def approve_user(request: Request, payload: ApproveUserRequest):
    """Approve a pending user and assign role."""
    current_user = get_current_user(request)
    service = MongoDBUserService()
    
    logger.info(f"Approving user {payload.uid} with role {payload.role} by {current_user.get('email')}")
    
    updated_user = await service.approve_user_with_role(
        request=request,
        uid=payload.uid,
        role=payload.role,
        approved_by=current_user.get('uid', 'unknown'),
        approved_by_email=current_user.get('email', 'unknown')
    )
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "success": True,
        "message": f"User approved as {payload.role}",
        "user": updated_user
    }

@router.delete("/{uid}", status_code=status.HTTP_200_OK)
@require_permission("USER_DELETE")
@require_tenant_context
async def delete_user(request: Request, uid: str):
    """Delete a user (reject or permanent delete)."""
    current_user = get_current_user(request)
    service = MongoDBUserService()
    
    logger.info(f"Deleting user {uid} by {current_user.get('email')}")
    
    deleted = await service.delete_user_profile(request, uid)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "success": True,
        "message": "User deleted successfully"
    }

@router.put("/{uid}/role", status_code=status.HTTP_200_OK)
@require_permission("USER_WRITE")
@require_tenant_context
async def update_user_role(request: Request, uid: str, payload: UpdateRoleRequest):
    """Update user role."""
    current_user = get_current_user(request)
    service = MongoDBUserService()
    
    logger.info(f"Updating role for user {uid} to {payload.role} by {current_user.get('email')}")
    
    updated_user = await service.update_user_status(
        request=request,
        uid=uid,
        new_status="active",  # Keep active when changing role
        approved_by=current_user.get('email', 'unknown'),
        new_role=payload.role
    )
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update Firebase claims
    tenant_info = request.state.tenant_info if hasattr(request.state, "tenant_info") else {}
    tenant_id = tenant_info.get("tenant_id", "master")
    
    from firebase_admin import auth
    auth.set_custom_user_claims(uid, {'role': payload.role, 'tenant_id': tenant_id})
    
    return {
        "success": True,
        "message": f"Role updated to {payload.role}",
        "user": updated_user
    }

@router.put("/{uid}/status", status_code=status.HTTP_200_OK)
@require_permission("USER_WRITE")
@require_tenant_context
async def update_user_status(request: Request, uid: str, payload: UpdateStatusRequest):
    """Update user status (suspend, activate, etc)."""
    current_user = get_current_user(request)
    service = MongoDBUserService()
    
    logger.info(f"Updating status for user {uid} to {payload.status} by {current_user.get('email')}")
    
    updated_user = await service.update_user_status(
        request=request,
        uid=uid,
        new_status=payload.status,
        approved_by=current_user.get('email', 'unknown')
    )
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "success": True,
        "message": f"Status updated to {payload.status}",
        "user": updated_user
    }