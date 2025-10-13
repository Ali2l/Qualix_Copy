"""Permission management API routes."""

from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Request, HTTPException, status, Path, Query
from pydantic import BaseModel
from datetime import datetime
import logging

from ..models.user import (
    PermissionUpdateRequest, 
    RoleChangeRequest, 
    BulkPermissionUpdate,
    UserPermissions
)
from ..services.permission_service import permission_service
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import (
    require_granular_permission, 
    require_tenant_context,
    get_user_context
)
from ..config.role_permissions import (
    get_role_permissions,
    get_all_permissions,
    PERMISSION_DESCRIPTIONS,
    PERMISSION_CATEGORIES,
    validate_role,
    validate_permission
)

router = APIRouter(prefix="/api/v1", tags=["permissions"])
logger = logging.getLogger(__name__)

class PermissionOverrideResponse(BaseModel):
    """Response model for permission override operations."""
    success: bool
    message: str
    permission: str
    new_value: bool
    is_override: bool  # True if different from role default

class UserPermissionsResponse(BaseModel):
    """Response model for user permissions."""
    uid: str
    email: str
    name: str
    role: str
    permissions: Dict[str, bool]
    overrides: Dict[str, bool]
    last_updated: Optional[str] = None
    updated_by: Optional[str] = None

class PermissionMetadataResponse(BaseModel):
    """Response model for permission metadata."""
    permissions: List[str]
    descriptions: Dict[str, str]
    categories: Dict[str, List[str]]
    roles: Dict[str, Dict[str, bool]]

class BulkUpdateResponse(BaseModel):
    """Response model for bulk operations."""
    success: bool
    message: str
    updated_count: int
    failed_users: List[str] = []

@router.get("/users/{uid}/permissions", response_model=UserPermissionsResponse)
@require_granular_permission("user_permissions")
@require_tenant_context
async def get_user_permissions(
    request: Request,
    uid: str = Path(..., description="User's Firebase UID")
) -> UserPermissionsResponse:
    """
    Get resolved permissions for a specific user (role defaults + overrides).
    
    Returns the user's final permissions after applying role defaults and individual overrides.
    """
    try:
        # Get user permissions from service
        permissions = await permission_service.get_user_permissions(request, uid)
        
        if not permissions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found or has no permissions"
            )
        
        # Get user info from database
        from ..db.tenant_router import tenant_router
        db = await tenant_router.get_tenant_db_from_request(request)
        user_doc = await db.users.find_one({"uid": uid})
        
        if not user_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get role defaults for comparison
        role_permissions = get_role_permissions(user_doc.get("role", ""))
        overrides = user_doc.get("permission_overrides", {})
        
        # Filter overrides to only include actual differences from role defaults
        actual_overrides = {}
        for perm, value in overrides.items():
            if perm in role_permissions and role_permissions[perm] != value:
                actual_overrides[perm] = value
        
        return UserPermissionsResponse(
            uid=uid,
            email=user_doc.get("email", ""),
            name=user_doc.get("name", ""),
            role=user_doc.get("role", ""),
            permissions=permissions,
            overrides=actual_overrides,
            last_updated=user_doc.get("permissions_updated_at"),
            updated_by=user_doc.get("permissions_updated_by")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get user permissions for {uid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user permissions"
        )

@router.put("/users/{uid}/permissions/{permission}", response_model=PermissionOverrideResponse)
@require_granular_permission("user_permissions")
@require_tenant_context
async def update_user_permission(
    request: Request,
    payload: PermissionUpdateRequest,
    uid: str = Path(..., description="User's Firebase UID"),
    permission: str = Path(..., description="Permission name")
) -> PermissionOverrideResponse:
    """
    Update a specific permission for a user (create/update override).
    
    If the new value matches the role default, the override will be removed.
    If the new value differs from the role default, an override will be created.
    """
    try:
        # Validate permission
        if not validate_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid permission: {permission}"
            )
        
        current_user = get_current_user(request)
        updated_by = current_user.get("email", "unknown")
        
        # Update the permission
        success = await permission_service.update_user_permission(
            request, uid, permission, payload.value, updated_by
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update permission"
            )
        
        # Check if this is an override (different from role default)
        from ..db.tenant_router import tenant_router
        db = await tenant_router.get_tenant_db_from_request(request)
        user_doc = await db.users.find_one({"uid": uid})
        
        if user_doc:
            role_permissions = get_role_permissions(user_doc.get("role", ""))
            role_default = role_permissions.get(permission, False)
            is_override = payload.value != role_default
        else:
            is_override = True
        
        return PermissionOverrideResponse(
            success=True,
            message=f"Permission {permission} updated successfully",
            permission=permission,
            new_value=payload.value,
            is_override=is_override
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update permission {permission} for user {uid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update permission"
        )

@router.delete("/users/{uid}/permissions/overrides")
@require_granular_permission("user_permissions")
@require_tenant_context
async def reset_user_permissions(
    request: Request,
    uid: str = Path(..., description="User's Firebase UID")
) -> Dict[str, Any]:
    """
    Reset user permissions to role defaults (remove all overrides).
    """
    try:
        current_user = get_current_user(request)
        updated_by = current_user.get("email", "unknown")
        
        success = await permission_service.reset_user_permissions(
            request, uid, updated_by
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found or no overrides to reset"
            )
        
        return {
            "success": True,
            "message": "User permissions reset to role defaults",
            "uid": uid
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to reset permissions for user {uid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reset permissions"
        )

@router.put("/users/{uid}/role", response_model=Dict[str, Any])
@require_granular_permission("user_permissions")
@require_tenant_context
async def update_user_role_with_permissions(
    request: Request,
    payload: RoleChangeRequest,
    uid: str = Path(..., description="User's Firebase UID")
) -> Dict[str, Any]:
    """
    Update user role and optionally clear permission overrides.
    
    By default, changing a user's role will clear all permission overrides
    to prevent conflicts with the new role's default permissions.
    """
    try:
        # Validate role
        if not validate_role(payload.new_role.value):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role: {payload.new_role}"
            )
        
        current_user = get_current_user(request)
        updated_by = current_user.get("email", "unknown")
        
        if payload.clear_overrides:
            # Update role and clear overrides (default behavior)
            success = await permission_service.update_user_role_and_clear_overrides(
                request, uid, payload.new_role.value, updated_by
            )
            message = f"Role updated to {payload.new_role} and permission overrides cleared"
        else:
            # Just update role, keep existing overrides
            from ..db.tenant_router import tenant_router
            db = await tenant_router.get_tenant_db_from_request(request)
            
            result = await db.users.update_one(
                {"uid": uid},
                {
                    "$set": {
                        "role": payload.new_role.value,
                        "updated_at": datetime.utcnow(),
                        "updated_by": updated_by
                    }
                }
            )
            success = result.modified_count > 0
            message = f"Role updated to {payload.new_role}, permission overrides preserved"
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found or role not updated"
            )
        
        return {
            "success": True,
            "message": message,
            "uid": uid,
            "new_role": payload.new_role,
            "overrides_cleared": payload.clear_overrides
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update role for user {uid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user role"
        )

@router.post("/users/permissions/bulk-update", response_model=BulkUpdateResponse)
@require_granular_permission("user_permissions")
@require_tenant_context
async def bulk_update_permissions(
    request: Request,
    payload: BulkPermissionUpdate
) -> BulkUpdateResponse:
    """
    Update a specific permission for multiple users at once.
    """
    try:
        # Validate permission
        if not validate_permission(payload.permission):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid permission: {payload.permission}"
            )
        
        current_user = get_current_user(request)
        updated_by = current_user.get("email", "unknown")
        
        updated_count = 0
        failed_users = []
        
        # Update each user individually
        for uid in payload.user_uids:
            try:
                success = await permission_service.update_user_permission(
                    request, uid, payload.permission, payload.value, updated_by
                )
                if success:
                    updated_count += 1
                else:
                    failed_users.append(uid)
            except Exception as e:
                logger.warning(f"Failed to update permission for user {uid}: {e}")
                failed_users.append(uid)
        
        return BulkUpdateResponse(
            success=len(failed_users) == 0,
            message=f"Updated {updated_count} users, {len(failed_users)} failed",
            updated_count=updated_count,
            failed_users=failed_users
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to bulk update permissions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to bulk update permissions"
        )

@router.get("/permissions/metadata", response_model=PermissionMetadataResponse)
@require_granular_permission("user_permissions")
async def get_permission_metadata(request: Request) -> PermissionMetadataResponse:
    """
    Get metadata about available permissions, roles, and their relationships.
    
    This endpoint provides information needed to build the permissions UI.
    """
    try:
        # Get all role permission configurations
        from ..config.role_permissions import ROLE_PERMISSIONS
        
        return PermissionMetadataResponse(
            permissions=get_all_permissions(),
            descriptions=PERMISSION_DESCRIPTIONS,
            categories=PERMISSION_CATEGORIES,
            roles=ROLE_PERMISSIONS
        )
        
    except Exception as e:
        logger.error(f"Failed to get permission metadata: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve permission metadata"
        )

@router.get("/users/permissions/overrides")
@require_granular_permission("user_permissions")
@require_tenant_context
async def get_users_with_overrides(
    request: Request,
    limit: int = Query(100, description="Maximum number of users to return")
) -> Dict[str, Any]:
    """
    Get all users who have permission overrides.
    
    Useful for administrators to see which users have custom permissions.
    """
    try:
        users = await permission_service.get_users_with_permission_overrides(request)
        
        # Limit results
        if limit > 0:
            users = users[:limit]
        
        # Add resolved permissions for each user
        enriched_users = []
        for user in users:
            try:
                permissions = await permission_service.get_user_permissions(request, user["uid"])
                role_permissions = get_role_permissions(user.get("role", ""))
                
                # Calculate actual overrides (only those different from role defaults)
                actual_overrides = {}
                for perm, value in user.get("permission_overrides", {}).items():
                    if perm in role_permissions and role_permissions[perm] != value:
                        actual_overrides[perm] = value
                
                enriched_users.append({
                    "uid": user["uid"],
                    "email": user.get("email"),
                    "name": user.get("name"),
                    "role": user.get("role"),
                    "overrides": actual_overrides,
                    "permissions_updated_at": user.get("permissions_updated_at"),
                    "permissions_updated_by": user.get("permissions_updated_by")
                })
            except Exception as e:
                logger.warning(f"Failed to enrich user {user.get('uid')}: {e}")
                # Include user without enrichment
                enriched_users.append(user)
        
        return {
            "users": enriched_users,
            "count": len(enriched_users),
            "total_with_overrides": len(users)
        }
        
    except Exception as e:
        logger.error(f"Failed to get users with overrides: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users with permission overrides"
        )
