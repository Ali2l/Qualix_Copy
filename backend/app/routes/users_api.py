"""User management API routes."""

from typing import Optional
from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel
# from ..services.user_service import UserService  # Disabled - using MongoDB alternative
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


# @router.post("/profile")
# async def create_user_profile(
#     request: Request,
#     user_data: CreateUserProfileRequest
# ):  # DISABLED - Firestore UserService not needed, using MongoDB alternative
@router.post("/profile")
async def create_user_profile(request: Request, user_data: CreateUserProfileRequest):
    return {"message": "Firestore user profile creation disabled - using MongoDB alternative"}


# @router.get("/profile/{uid}")
# async def get_user_profile(uid: str, request: Request):  # DISABLED - Firestore UserService not needed
@router.get("/profile/{uid}")
async def get_user_profile(uid: str, request: Request):
    return {"message": "Firestore user profile retrieval disabled - using MongoDB alternative"}


# @router.put("/{uid}/status")
# @require_super_admin()
# async def update_user_status(uid: str, request: Request, status_data: UpdateUserStatusRequest):  # DISABLED
@router.put("/{uid}/status")
@require_super_admin()
async def update_user_status(uid: str, request: Request, status_data: UpdateUserStatusRequest):
    return {"message": "Firestore user status update disabled - using MongoDB alternative"}


# @router.post("/{uid}/approve")
# @require_super_admin()
# async def approve_user_with_role(uid: str, request: Request, approval_data: UpdateUserStatusRequest):  # DISABLED
@router.post("/{uid}/approve")
@require_super_admin()
async def approve_user_with_role(uid: str, request: Request, approval_data: UpdateUserStatusRequest):
    return {"message": "Firestore user approval disabled - using MongoDB alternative"}


# @router.get("/pending")
# @require_super_admin()
# async def list_pending_users(request: Request):  # DISABLED - Firestore UserService not needed
@router.get("/pending")
@require_super_admin()
async def list_pending_users(request: Request):
    return {"message": "Firestore pending users list disabled - using MongoDB alternative"}


# @router.get("/")
# @require_super_admin()
# async def list_all_users(request: Request):  # DISABLED - Firestore UserService not needed
@router.get("/")
@require_super_admin()
async def list_all_users(request: Request):
    return {"message": "Firestore users list disabled - using MongoDB alternative"}


# @router.delete("/{uid}")
# @require_super_admin()
# async def delete_user_profile(uid: str, request: Request):  # DISABLED - Firestore UserService not needed
@router.delete("/{uid}")
@require_super_admin()
async def delete_user_profile(uid: str, request: Request):
    return {"message": "Firestore user deletion disabled - using MongoDB alternative"}