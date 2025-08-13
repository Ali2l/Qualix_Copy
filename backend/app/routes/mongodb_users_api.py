"""Users API routes using MongoDB."""

from fastapi import APIRouter, Request
from ..services.mongodb_user_service import MongoDBUserService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.get("/pending")
async def get_pending_users(request: Request):
    """Get all users with pending status."""
    user = get_current_user(request)
    service = MongoDBUserService()
    
    # Only allow admins to see pending users
    if user.get("role") not in ["super_admin", "tenant_admin"]:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    pending_users = await service.list_pending_users(request)
    
    return {
        "data": pending_users,
        "total": len(pending_users)
    }

@router.get("/")
async def get_all_users(request: Request):
    """Get all users."""
    user = get_current_user(request)
    service = MongoDBUserService()
    
    # Only allow admins to see all users
    if user.get("role") not in ["super_admin", "tenant_admin"]:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    all_users = await service.list_all_users(request)
    
    return {
        "data": all_users,
        "total": len(all_users)
    }