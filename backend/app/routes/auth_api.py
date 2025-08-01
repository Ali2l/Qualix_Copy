"""Authentication and user management API routes."""

from typing import Optional
from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel
from firebase_admin import auth
from ..services.user_service import UserService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_super_admin

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


# Request models
class SetRoleRequest(BaseModel):
    uid: str
    role: str


@router.post("/set-role")
@require_super_admin()
async def set_user_role(
    request: Request,
    role_data: SetRoleRequest
):
    """
    Set Firebase custom claims for a user. Super admin only.
    
    Args:
        role_data: Contains uid and role to set
        
    Returns:
        Success confirmation
    """
    try:
        current_user = get_current_user(request)
        
        # Validate role
        valid_roles = ['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']
        if role_data.role not in valid_roles:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}"
            )
        
        # Set custom claims in Firebase Auth
        custom_claims = {
            'role': role_data.role,
            'tenant_id': current_user.get('tenant_id', 'default-tenant')  # Use current admin's tenant
        }
        
        auth.set_custom_user_claims(role_data.uid, custom_claims)
        
        return {
            "message": f"Successfully set role '{role_data.role}' for user {role_data.uid}",
            "uid": role_data.uid,
            "role": role_data.role,
            "custom_claims": custom_claims
        }
        
    except auth.UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in Firebase Auth"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set user role: {str(e)}"
        )


@router.get("/verify-claims/{uid}")
@require_super_admin()
async def verify_user_claims(
    uid: str,
    request: Request
):
    """
    Verify Firebase custom claims for a user. Super admin only.
    
    Args:
        uid: User ID to check
        
    Returns:
        User's current custom claims
    """
    try:
        user_record = auth.get_user(uid)
        
        return {
            "uid": uid,
            "email": user_record.email,
            "custom_claims": user_record.custom_claims or {},
            "disabled": user_record.disabled,
            "email_verified": user_record.email_verified
        }
        
    except auth.UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in Firebase Auth"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify user claims: {str(e)}"
        )