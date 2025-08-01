"""User management API routes."""

from typing import Optional
from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel
from ..services.user_service import UserService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_super_admin

router = APIRouter(prefix="/api/v1/users", tags=["users"])


# Request/Response models
class CreateUserProfileRequest(BaseModel):
    uid: str
    email: str
    displayName: str
    role: str = "pending"
    status: str = "pending"


class UpdateUserStatusRequest(BaseModel):
    status: str  # "approved" or "rejected"
    role: Optional[str] = None


@router.post("/profile")
async def create_user_profile(
    request: Request,
    user_data: CreateUserProfileRequest
):
    """Create a new user profile in Firestore."""
    service = UserService()
    
    profile = await service.create_user_profile(
        uid=user_data.uid,
        email=user_data.email,
        display_name=user_data.displayName,
        role=user_data.role,
        user_status=user_data.status
    )
    
    return {
        "data": profile,
        "message": "User profile created successfully"
    }


@router.get("/profile/{uid}")
async def get_user_profile(
    uid: str,
    request: Request
):
    """Get user profile by UID."""
    user = get_current_user(request)
    service = UserService()
    
    # Users can only access their own profile unless they're admin
    if user["uid"] != uid and user.get("role") not in ["tenant_admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    profile = await service.get_user_profile(uid)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )
    
    return {
        "data": profile,
        "message": "User profile retrieved successfully"
    }


@router.put("/{uid}/status")
@require_super_admin()
async def update_user_status(
    uid: str,
    request: Request,
    status_data: UpdateUserStatusRequest
):
    """Update user status (approve/reject). Super admin only."""
    user = get_current_user(request)
    service = UserService()
    
    updated_profile = await service.update_user_status(
        uid=uid,
        new_status=status_data.status,
        approved_by=user["email"] or user["uid"],
        new_role=status_data.role
    )
    
    if not updated_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    action = "approved" if status_data.status == "approved" else "rejected"
    
    return {
        "data": updated_profile,
        "message": f"User {action} successfully"
    }


@router.post("/{uid}/approve")
@require_super_admin()
async def approve_user_with_role(
    uid: str,
    request: Request,
    approval_data: UpdateUserStatusRequest
):
    """Approve user and set Firebase custom claims. Super admin only."""
    user = get_current_user(request)
    service = UserService()
    
    # Default role if not specified
    role = approval_data.role or "qa_engineer"
    
    updated_profile = await service.approve_user_with_role(
        uid=uid,
        role=role,
        approved_by=user["uid"],
        approved_by_email=user["email"] or user["uid"]
    )
    
    if not updated_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "data": updated_profile,
        "message": f"User approved successfully with role '{role}'"
    }


@router.get("/pending")
@require_super_admin()
async def list_pending_users(request: Request):
    """List all users with pending status. Super admin only."""
    service = UserService()
    
    pending_users = await service.list_pending_users()
    
    return {
        "data": pending_users,
        "total": len(pending_users),
        "message": "Pending users retrieved successfully"
    }


@router.get("/")
@require_super_admin()
async def list_all_users(request: Request):
    """List all users. Super admin only."""
    service = UserService()
    
    users = await service.list_all_users()
    
    return {
        "data": users,
        "total": len(users),
        "message": "Users retrieved successfully"
    }


@router.delete("/{uid}")
@require_super_admin()
async def delete_user_profile(
    uid: str,
    request: Request
):
    """Delete user profile. Super admin only."""
    service = UserService()
    
    deleted = await service.delete_user_profile(uid)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "message": f"User {uid} deleted successfully"
    }