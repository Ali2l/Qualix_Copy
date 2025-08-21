"""
Tenant User Service for managing users within tenant databases.

This service provides CRUD operations for tenant users using the database-per-tenant
architecture with proper data isolation and role-based access control.
"""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from fastapi import Request, HTTPException, status
from pymongo import MongoClient
from pymongo.collection import Collection
from bson import ObjectId
import secrets
import logging

from ..db.tenant_router import get_tenant_db_from_request
from ..models.tenant import (
    TenantUser, CreateTenantUserRequest, UpdateTenantUserRequest,
    TenantUserResponse, UserStatus, InviteUserRequest,
    TenantUserInvitation
)
from ..models.common import UserRole
from ..middleware.auth_middleware import get_current_user
from .firebase_service import FirebaseService

logger = logging.getLogger(__name__)


class TenantUserService:
    """Service for managing tenant users with MongoDB operations."""
    
    def __init__(self):
        self.collection_name = "users"
        self.invitations_collection = "user_invitations"
        self.firebase_service = FirebaseService()

    async def get_tenant_users_collection(self, request: Request) -> Collection:
        """Get the users collection for the current tenant."""
        db = await get_tenant_db_from_request(request)
        return db[self.collection_name]
    
    async def get_invitations_collection(self, request: Request) -> Collection:
        """Get the invitations collection for the current tenant."""
        db = await get_tenant_db_from_request(request)
        return db[self.invitations_collection]

    async def list_users(
        self, 
        request: Request,
        skip: int = 0,
        limit: int = 50,
        role_filter: Optional[str] = None,
        status_filter: Optional[str] = None,
        search: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List users in the tenant with pagination and filtering.
        
        Args:
            request: FastAPI request object
            skip: Number of records to skip
            limit: Maximum number of records to return
            role_filter: Filter by user role
            status_filter: Filter by user status
            search: Search term for name/email
            
        Returns:
            Dictionary containing users list and metadata
        """
        try:
            collection = await self.get_tenant_users_collection(request)
            
            # Build query filter
            query_filter = {}
            
            if role_filter:
                query_filter["role"] = role_filter
                
            if status_filter:
                query_filter["status"] = status_filter
                
            if search:
                query_filter["$or"] = [
                    {"name": {"$regex": search, "$options": "i"}},
                    {"email": {"$regex": search, "$options": "i"}}
                ]
            
            # Get total count
            total_count = await collection.count_documents(query_filter)
            
            # Get users with pagination
            cursor = collection.find(query_filter).skip(skip).limit(limit)
            users = await cursor.to_list(length=limit)
            
            # Convert ObjectId to string and format response
            formatted_users = []
            for user in users:
                user["id"] = str(user["_id"])
                del user["_id"]
                formatted_users.append(TenantUserResponse(**user))
            
            return {
                "users": formatted_users,
                "total": total_count,
                "skip": skip,
                "limit": limit
            }
            
        except Exception as e:
            logger.error(f"Error listing users: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve users"
            )

    async def get_user_by_id(self, request: Request, user_id: str) -> TenantUserResponse:
        """
        Get a specific user by ID.
        
        Args:
            request: FastAPI request object
            user_id: User ID to retrieve
            
        Returns:
            User information
        """
        try:
            collection = await self.get_tenant_users_collection(request)
            
            user = await collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            user["id"] = str(user["_id"])
            del user["_id"]
            
            return TenantUserResponse(**user)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve user"
            )

    async def create_user(
        self, 
        request: Request, 
        user_data: CreateTenantUserRequest
    ) -> TenantUserResponse:
        """
        Create a new user in the tenant.
        
        Args:
            request: FastAPI request object
            user_data: User creation data
            
        Returns:
            Created user information
        """
        try:
            current_user = get_current_user(request)
            collection = await self.get_tenant_users_collection(request)
            
            # Check if user with email already exists
            existing_user = await collection.find_one({"email": user_data.email})
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this email already exists"
                )
            
            # Create user document
            now = datetime.utcnow()
            user_doc = {
                "firebase_uid": "",  # Will be set when user accepts invitation
                "name": user_data.name,
                "email": user_data.email.lower(),
                "role": user_data.role,
                "status": user_data.status,
                "department": user_data.department,
                "job_title": user_data.job_title,
                "notes": user_data.notes,
                "permissions": self._get_default_permissions(user_data.role),
                "preferences": {},
                "profile_picture_url": None,
                "phone": None,
                "email_verified": False,
                "two_factor_enabled": False,
                "last_login": None,
                "last_password_change": None,
                "force_password_change": True,
                "invited_by": current_user.get("uid"),
                "invitation_sent_at": now if user_data.send_invitation else None,
                "invitation_accepted_at": None,
                "onboarding_completed": False,
                "projects_assigned": [],
                "created_at": now,
                "updated_at": now,
                "created_by": current_user.get("uid")
            }
            
            # Insert user
            result = await collection.insert_one(user_doc)
            user_doc["id"] = str(result.inserted_id)
            del user_doc["_id"]
            
            # Send invitation if requested
            if user_data.send_invitation:
                await self._send_user_invitation(request, user_data.email, user_data.role)
            
            logger.info(f"Created user {user_data.email} with ID {user_doc['id']}")
            return TenantUserResponse(**user_doc)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )

    async def update_user(
        self, 
        request: Request, 
        user_id: str, 
        user_data: UpdateTenantUserRequest
    ) -> TenantUserResponse:
        """
        Update an existing user.
        
        Args:
            request: FastAPI request object
            user_id: User ID to update
            user_data: Updated user data
            
        Returns:
            Updated user information
        """
        try:
            collection = await self.get_tenant_users_collection(request)
            
            # Check if user exists
            existing_user = await collection.find_one({"_id": ObjectId(user_id)})
            if not existing_user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Build update document
            update_doc = {"updated_at": datetime.utcnow()}
            
            if user_data.name is not None:
                update_doc["name"] = user_data.name
            if user_data.role is not None:
                update_doc["role"] = user_data.role
            if user_data.status is not None:
                update_doc["status"] = user_data.status
            if user_data.department is not None:
                update_doc["department"] = user_data.department
            if user_data.job_title is not None:
                update_doc["job_title"] = user_data.job_title
            if user_data.notes is not None:
                update_doc["notes"] = user_data.notes
            if user_data.permissions is not None:
                update_doc["permissions"] = user_data.permissions
            if user_data.preferences is not None:
                update_doc["preferences"] = user_data.preferences
            
            # Update user
            await collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_doc}
            )
            
            # Return updated user
            updated_user = await collection.find_one({"_id": ObjectId(user_id)})
            updated_user["id"] = str(updated_user["_id"])
            del updated_user["_id"]
            
            logger.info(f"Updated user {user_id}")
            return TenantUserResponse(**updated_user)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user"
            )

    async def delete_user(self, request: Request, user_id: str) -> Dict[str, str]:
        """
        Delete a user (soft delete - change status to inactive).
        
        Args:
            request: FastAPI request object
            user_id: User ID to delete
            
        Returns:
            Success message
        """
        try:
            collection = await self.get_tenant_users_collection(request)
            
            # Check if user exists
            user = await collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Soft delete - update status to inactive
            await collection.update_one(
                {"_id": ObjectId(user_id)},
                {
                    "$set": {
                        "status": UserStatus.INACTIVE,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            logger.info(f"Deleted user {user_id}")
            return {"message": "User deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete user"
            )

    async def reset_user_password(self, request: Request, user_id: str) -> Dict[str, str]:
        """
        Initiate password reset for a user via Firebase.
        
        Args:
            request: FastAPI request object
            user_id: User ID to reset password for
            
        Returns:
            Success message
        """
        try:
            collection = await self.get_tenant_users_collection(request)
            
            # Get user
            user = await collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            user_email = user.get("email")
            if not user_email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User email not found"
                )
            
            # Send Firebase password reset email
            try:
                await self.firebase_service.send_password_reset_email(user_email)
                
                # Update user record to mark password reset initiated
                await collection.update_one(
                    {"_id": ObjectId(user_id)},
                    {
                        "$set": {
                            "force_password_change": True,
                            "last_password_reset_request": datetime.utcnow(),
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                
                logger.info(f"Password reset email sent to {user_email} for user {user_id}")
                return {"message": "Password reset email sent successfully"}
                
            except Exception as firebase_error:
                logger.error(f"Failed to send password reset email: {str(firebase_error)}")
                # Still mark the user as requiring password change
                await collection.update_one(
                    {"_id": ObjectId(user_id)},
                    {
                        "$set": {
                            "force_password_change": True,
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                return {"message": "Password reset initiated - user will need to reset password on next login"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error resetting password for user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to reset user password"
            )

    async def update_user_permissions(
        self, 
        request: Request, 
        user_id: str, 
        permissions: Dict[str, bool]
    ) -> TenantUserResponse:
        """
        Update user permissions.
        
        Args:
            request: FastAPI request object
            user_id: User ID to update permissions for
            permissions: Permission settings
            
        Returns:
            Updated user information
        """
        try:
            collection = await self.get_tenant_users_collection(request)
            
            # Update permissions
            await collection.update_one(
                {"_id": ObjectId(user_id)},
                {
                    "$set": {
                        "permissions": permissions,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            # Return updated user
            updated_user = await collection.find_one({"_id": ObjectId(user_id)})
            if not updated_user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            updated_user["id"] = str(updated_user["_id"])
            del updated_user["_id"]
            
            return TenantUserResponse(**updated_user)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating permissions for user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user permissions"
            )

    def _get_default_permissions(self, role: UserRole) -> Dict[str, bool]:
        """Get default permissions for a given role."""
        role_permissions = {
            UserRole.VIEWER: {
                "canViewDashboard": True,
                "canGenerateTests": False,
                "canManageUserStories": False,
                "canApproveTestCases": False,
                "canViewUsers": False,
                "canCreateUsers": False,
                "canEditUsers": False,
                "canDeleteUsers": False,
                "canManageRoles": False,
                "canManageIntegrations": False,
                "canViewReports": False,
                "canExportData": False,
                "canManageSettings": False,
                "canViewAuditLogs": False,
                "canManageTenants": False,
                "canAccessAdminDashboard": False,
            },
            UserRole.QA_ENGINEER: {
                "canViewDashboard": True,
                "canGenerateTests": True,
                "canManageUserStories": True,
                "canApproveTestCases": False,
                "canViewUsers": False,
                "canCreateUsers": False,
                "canEditUsers": False,
                "canDeleteUsers": False,
                "canManageRoles": False,
                "canManageIntegrations": False,
                "canViewReports": False,
                "canExportData": False,
                "canManageSettings": False,
                "canViewAuditLogs": False,
                "canManageTenants": False,
                "canAccessAdminDashboard": False,
            },
            UserRole.PROJECT_MANAGER: {
                "canViewDashboard": True,
                "canGenerateTests": True,
                "canManageUserStories": True,
                "canApproveTestCases": True,
                "canViewUsers": True,
                "canCreateUsers": False,
                "canEditUsers": False,
                "canDeleteUsers": False,
                "canManageRoles": False,
                "canManageIntegrations": True,
                "canViewReports": True,
                "canExportData": True,
                "canManageSettings": False,
                "canViewAuditLogs": False,
                "canManageTenants": False,
                "canAccessAdminDashboard": False,
            },
            UserRole.TENANT_ADMIN: {
                "canViewDashboard": True,
                "canGenerateTests": True,
                "canManageUserStories": True,
                "canApproveTestCases": True,
                "canViewUsers": True,
                "canCreateUsers": True,
                "canEditUsers": True,
                "canDeleteUsers": True,
                "canManageRoles": True,
                "canManageIntegrations": True,
                "canViewReports": True,
                "canExportData": True,
                "canManageSettings": True,
                "canViewAuditLogs": True,
                "canManageTenants": False,
                "canAccessAdminDashboard": False,
            },
            UserRole.SUPER_ADMIN: {
                "canViewDashboard": True,
                "canGenerateTests": True,
                "canManageUserStories": True,
                "canApproveTestCases": True,
                "canViewUsers": True,
                "canCreateUsers": True,
                "canEditUsers": True,
                "canDeleteUsers": True,
                "canManageRoles": True,
                "canManageIntegrations": True,
                "canViewReports": True,
                "canExportData": True,
                "canManageSettings": True,
                "canViewAuditLogs": True,
                "canManageTenants": True,
                "canAccessAdminDashboard": True,
            },
        }
        
        return role_permissions.get(role, role_permissions[UserRole.VIEWER])

    async def _send_user_invitation(
        self, 
        request: Request, 
        email: str, 
        role: UserRole
    ) -> None:
        """Send invitation email to new user."""
        try:
            current_user = get_current_user(request)
            invitations_collection = await self.get_invitations_collection(request)
            
            # Create invitation record
            invitation_token = secrets.token_urlsafe(32)
            expires_at = datetime.utcnow() + timedelta(days=7)  # 7 days expiry
            
            invitation_doc = {
                "email": email.lower(),
                "role": role,
                "invited_by": current_user.get("uid"),
                "invitation_token": invitation_token,
                "expires_at": expires_at,
                "status": "pending",
                "sent_at": datetime.utcnow(),
                "accepted_at": None,
                "personal_message": None,
                "notes": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            await invitations_collection.insert_one(invitation_doc)
            
            # TODO: Send actual email invitation using Firebase or email service
            logger.info(f"Invitation created for {email} with token {invitation_token}")
            
        except Exception as e:
            logger.error(f"Error sending invitation to {email}: {str(e)}")
            # Don't raise exception here as user creation should succeed even if invitation fails
