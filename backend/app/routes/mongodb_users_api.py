"""Users API routes using MongoDB."""

from fastapi import APIRouter, Request
from ..services.mongodb_user_service import MongoDBUserService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_permission, require_tenant_context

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
    
    return {
        "data": all_users,
        "total": len(all_users)
    }