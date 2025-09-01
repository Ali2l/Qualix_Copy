"""Authentication and user management API routes."""

from typing import Optional
from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel
from firebase_admin import auth
# from ..services.user_service import UserService  # Disabled - using MongoDB alternative
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_role

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


# Request models
class SetRoleRequest(BaseModel):
    uid: str
    role: str


@router.post("/set-role")
@require_role("super_admin")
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
@require_role("super_admin")
async def verify_user_claims(
    request: Request,
    uid: str,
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


class PasswordChangeCompleteResponse(BaseModel):
    message: str
    uid: str
    custom_claims: dict


@router.post("/password-change/complete", response_model=PasswordChangeCompleteResponse)
async def password_change_complete(request: Request):
    """
    Clear the require_password_change flag in custom claims after the user has
    successfully updated their password via Firebase client SDK.

    Requires authentication. No request body is needed.
    """
    try:
        user = get_current_user(request)
        uid = user.get("uid")
        if not uid:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

        user_record = auth.get_user(uid)
        claims = dict(user_record.custom_claims or {})
        # Remove the flag
        if "require_password_change" in claims:
            claims.pop("require_password_change", None)

        auth.set_custom_user_claims(uid, claims)

        return PasswordChangeCompleteResponse(
            message="Password change requirement cleared",
            uid=uid,
            custom_claims=claims,
        )
    except auth.UserNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to update claims: {str(e)}")


@router.get("/me")
async def get_me(request: Request):
    """
    Return the current authenticated user's info and custom claims.
    """
    try:
        user = get_current_user(request)
        uid = user.get("uid")
        user_record = auth.get_user(uid)
        return {
            "uid": uid,
            "email": user_record.email,
            "custom_claims": user_record.custom_claims or {},
            "email_verified": user_record.email_verified,
            "disabled": user_record.disabled,
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to fetch current user: {str(e)}")