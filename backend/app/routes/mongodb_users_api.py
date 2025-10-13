"""Users API routes using MongoDB."""

from fastapi import APIRouter, Request, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from firebase_admin import auth
from datetime import datetime
from ..services.mongodb_user_service import MongoDBUserService
from ..services.permission_service import permission_service
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_permission, require_tenant_context
from ..config.role_permissions import get_role_permissions
import logging

logger = logging.getLogger(__name__)

class ApproveUserRequest(BaseModel):
    uid: str
    role: str

class UpdateRoleRequest(BaseModel):
    role: str

class UpdateStatusRequest(BaseModel):
    status: str

class CreateUserRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str
    status: str  # 'pending' or 'approved'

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
    """Get all users with permission override information."""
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
        
        # Add permission override information
        permission_overrides = u.get("permission_overrides", {})
        role_permissions = get_role_permissions(role or "viewer")
        
        # Calculate actual overrides (only those different from role defaults)
        actual_overrides = {}
        for perm, value in permission_overrides.items():
            if perm in role_permissions and role_permissions[perm] != value:
                actual_overrides[perm] = value
        
        # Add permission metadata
        u["has_permission_overrides"] = len(actual_overrides) > 0
        u["permission_override_count"] = len(actual_overrides)
        u["permissions_updated_at"] = u.get("permissions_updated_at")
        u["permissions_updated_by"] = u.get("permissions_updated_by")
        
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
    
    logger.info(f"Approving user uid={payload.uid} with role {payload.role} by {current_user.get('email')}")
    
    updated_user = await service.approve_user_with_role(
        request=request,
        uid=payload.uid,
        role=payload.role,
        approved_by=current_user.get('uid', 'unknown'),
        approved_by_email=current_user.get('email', 'unknown')
    )
    
    if not updated_user:
        logger.error(f"User with uid={payload.uid} not found in database")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found with uid: {payload.uid}"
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
    """Update user role and clear permission overrides."""
    current_user = get_current_user(request)
    
    logger.info(f"Updating role for user {uid} to {payload.role} by {current_user.get('email')}")
    
    # Use the permission service to update role and clear overrides
    success = await permission_service.update_user_role_and_clear_overrides(
        request, uid, payload.role, current_user.get('email', 'unknown')
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "success": True,
        "message": f"Role updated to {payload.role} and permission overrides cleared",
        "uid": uid,
        "new_role": payload.role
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

@router.post("/", status_code=status.HTTP_201_CREATED)
@require_permission("USER_WRITE")
@require_tenant_context
async def create_user(request: Request, user_data: CreateUserRequest):
    """Create a new user with Firebase account and MongoDB profile."""
    current_user = get_current_user(request)
    service = MongoDBUserService()
    
    logger.info(f"Creating user {user_data.email} with role {user_data.role} and status {user_data.status} by {current_user.get('email')}")
    
    try:
        # Step 1: Create Firebase user with email and password
        firebase_user = auth.create_user(
            email=user_data.email,
            password=user_data.password,
            display_name=user_data.name,
            email_verified=True  # Admin-created users are pre-verified
        )
        
        logger.info(f"Created Firebase user: {firebase_user.email} (UID: {firebase_user.uid})")
        
        # Step 2: Create MongoDB user profile
        user_doc = {
            "uid": firebase_user.uid,
            "firebase_uid": firebase_user.uid,
            "email": user_data.email,
            "name": user_data.name,
            "role": user_data.role,
            "status": "active" if user_data.status == "approved" else "pending",
            "created_at": datetime.utcnow(),
            "created_by": current_user.get('email', 'admin')
        }
        
        # Get tenant-specific database
        from ..db.tenant_router import tenant_router
        db = await tenant_router.get_tenant_db_from_request(request)
        result = await db.users.insert_one(user_doc)
        
        logger.info(f"Created MongoDB user profile with ID: {result.inserted_id}")
        
        # Step 3: Set Firebase custom claims if user is approved
        if user_data.status == "approved":
            tenant_info = request.state.tenant_info if hasattr(request.state, "tenant_info") else {}
            tenant_id = tenant_info.get("tenant_id", "master")
            
            custom_claims = {
                "role": user_data.role,
                "approved": True,
                "tenant_id": tenant_id
            }
            
            auth.set_custom_user_claims(firebase_user.uid, custom_claims)
            logger.info(f"Set Firebase custom claims for {firebase_user.uid}: {custom_claims}")
        
        return {
            "success": True,
            "message": f"User {user_data.name} created successfully",
            "uid": firebase_user.uid,
            "status": user_doc["status"]
        }
        
    except auth.EmailAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists"
        )
    except Exception as e:
        logger.error(f"Failed to create user: {e}")
        # Clean up Firebase user if MongoDB creation failed
        try:
            if 'firebase_user' in locals():
                auth.delete_user(firebase_user.uid)
                logger.info(f"Cleaned up Firebase user {firebase_user.uid} after error")
        except Exception as cleanup_error:
            logger.error(f"Failed to cleanup Firebase user: {cleanup_error}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user: {str(e)}"
        )