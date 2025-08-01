"""
Authorization decorators and functions for role-based access control.

This module provides decorators and utility functions for implementing
role-based authorization in the Qualix platform.
"""

from typing import List, Optional, Callable, Any
from functools import wraps
from fastapi import HTTPException, Request, status
import logging

from .auth_middleware import get_current_user
from .tenant_middleware import get_tenant_context

logger = logging.getLogger(__name__)


class RoleHierarchy:
    """
    Defines the role hierarchy and permission levels for the platform.
    
    Roles are ordered from lowest to highest permission level:
    - viewer: Read-only access
    - qa_engineer: Can create and manage test cases
    - project_manager: Can manage projects and approve test cases
    - tenant_admin: Full access within tenant
    - super_admin: Platform-wide access across all tenants
    """
    
    ROLES = {
        "viewer": 0,
        "qa_engineer": 1,
        "project_manager": 2,
        "tenant_admin": 3,
        "super_admin": 4
    }
    
    @classmethod
    def get_role_level(cls, role: str) -> int:
        """Get numeric level for a role."""
        return cls.ROLES.get(role, 0)
    
    @classmethod
    def has_minimum_role(cls, user_role: str, required_role: str) -> bool:
        """Check if user role meets minimum requirement."""
        user_level = cls.get_role_level(user_role)
        required_level = cls.get_role_level(required_role)
        return user_level >= required_level
    
    @classmethod
    def is_valid_role(cls, role: str) -> bool:
        """Check if role is valid."""
        return role in cls.ROLES
    
    @classmethod
    def can_delete_user_story(cls, user_role: str) -> bool:
        """Check if user can delete user stories."""
        # Only tenant_admin and super_admin can delete user stories
        return user_role in ["tenant_admin", "super_admin"]


class ProjectPermissions:
    """
    Defines specific permissions for project operations.
    """
    
    # Roles that can read projects
    READ_ROLES = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    
    # Roles that can create projects
    CREATE_ROLES = ["project_manager", "tenant_admin", "super_admin"]
    
    # Roles that can update projects
    UPDATE_ROLES = ["project_manager", "tenant_admin", "super_admin"]
    
    # Roles that can archive/delete projects
    DELETE_ROLES = ["tenant_admin", "super_admin"]
    
    @classmethod
    def can_read(cls, user_role: str) -> bool:
        """Check if user can read projects."""
        return user_role in cls.READ_ROLES
    
    @classmethod
    def can_create(cls, user_role: str) -> bool:
        """Check if user can create projects."""
        return user_role in cls.CREATE_ROLES
    
    @classmethod
    def can_update(cls, user_role: str) -> bool:
        """Check if user can update projects."""
        return user_role in cls.UPDATE_ROLES
    
    @classmethod
    def can_delete(cls, user_role: str) -> bool:
        """Check if user can delete/archive projects."""
        return user_role in cls.DELETE_ROLES


def get_user_context(request: Request) -> dict:
    """
    Extract complete user context from request.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Dictionary containing user and tenant context
        
    Raises:
        HTTPException: If user context is not available
    """
    try:
        user = get_current_user(request)
        tenant_context = get_tenant_context(request)
        
        return {
            "user": user,
            "tenant": tenant_context,
            "user_id": user["uid"],
            "user_role": user.get("role", "viewer"),
            "tenant_id": tenant_context["tenant_id"],
            "is_super_admin": user.get("role") == "super_admin"
        }
    except Exception as e:
        logger.error(f"Failed to get user context: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User context not available"
        )


def require_role(required_role: str):
    """
    Decorator to require a minimum role for endpoint access.
    
    Args:
        required_role: Minimum required role (uses role hierarchy)
        
    Returns:
        Decorator function
        
    Example:
        @require_role("project_manager")
        async def create_project(request: Request):
            # Only project_manager, tenant_admin, and super_admin can access
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            try:
                user_context = get_user_context(request)
                user_role = user_context["user_role"]
                
                # Check if user has minimum required role
                if not RoleHierarchy.has_minimum_role(user_role, required_role):
                    logger.warning(
                        f"Access denied: user {user_context['user_id']} with role {user_role} "
                        f"attempted to access endpoint requiring {required_role}"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions. Required role: {required_role} or higher"
                    )
                
                logger.debug(
                    f"Role check passed: user {user_context['user_id']} with role {user_role} "
                    f"accessing endpoint requiring {required_role}"
                )
                
                return await func(request, *args, **kwargs)
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Role authorization error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Authorization check failed"
                )
        
        return wrapper
    return decorator


def require_any_role(allowed_roles: List[str]):
    """
    Decorator to require any of the specified roles for endpoint access.
    
    Args:
        allowed_roles: List of allowed roles (exact match, no hierarchy)
        
    Returns:
        Decorator function
        
    Example:
        @require_any_role(["project_manager", "tenant_admin"])
        async def special_operation(request: Request):
            # Only project_manager or tenant_admin can access (not super_admin)
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            try:
                user_context = get_user_context(request)
                user_role = user_context["user_role"]
                
                # Check if user has any of the allowed roles
                if user_role not in allowed_roles:
                    logger.warning(
                        f"Access denied: user {user_context['user_id']} with role {user_role} "
                        f"attempted to access endpoint requiring one of {allowed_roles}"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions. Required role: one of {', '.join(allowed_roles)}"
                    )
                
                logger.debug(
                    f"Role check passed: user {user_context['user_id']} with role {user_role} "
                    f"accessing endpoint allowing {allowed_roles}"
                )
                
                return await func(request, *args, **kwargs)
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Role authorization error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Authorization check failed"
                )
        
        return wrapper
    return decorator


def require_project_permission(permission: str):
    """
    Decorator to require specific project permissions.
    
    Args:
        permission: Required permission (read, create, update, delete)
        
    Returns:
        Decorator function
        
    Example:
        @require_project_permission("create")
        async def create_project(request: Request):
            # Only roles with project creation permission can access
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            try:
                user_context = get_user_context(request)
                user_role = user_context["user_role"]
                
                # Check permission based on type
                has_permission = False
                if permission == "read":
                    has_permission = ProjectPermissions.can_read(user_role)
                elif permission == "create":
                    has_permission = ProjectPermissions.can_create(user_role)
                elif permission == "update":
                    has_permission = ProjectPermissions.can_update(user_role)
                elif permission == "delete":
                    has_permission = ProjectPermissions.can_delete(user_role)
                else:
                    logger.error(f"Invalid permission type: {permission}")
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Invalid permission configuration"
                    )
                
                if not has_permission:
                    logger.warning(
                        f"Access denied: user {user_context['user_id']} with role {user_role} "
                        f"attempted to perform {permission} operation on projects"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions for {permission} operation on projects"
                    )
                
                logger.debug(
                    f"Permission check passed: user {user_context['user_id']} with role {user_role} "
                    f"performing {permission} operation on projects"
                )
                
                return await func(request, *args, **kwargs)
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Project permission authorization error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Authorization check failed"
                )
        
        return wrapper
    return decorator


def require_tenant_admin():
    """
    Decorator to require tenant admin or super admin role.
    
    Returns:
        Decorator function
        
    Example:
        @require_tenant_admin()
        async def admin_operation(request: Request):
            # Only tenant_admin or super_admin can access
            pass
    """
    return require_any_role(["tenant_admin", "super_admin"])


def require_super_admin():
    """
    Decorator to require super admin role only.
    
    Returns:
        Decorator function
        
    Example:
        @require_super_admin()
        async def platform_operation(request: Request):
            # Only super_admin can access
            pass
    """
    return require_any_role(["super_admin"])


def validate_resource_access(
    request: Request,
    resource_tenant_id: str,
    required_permission: Optional[str] = None
) -> dict:
    """
    Validate user access to a specific resource with tenant isolation.
    
    Args:
        request: FastAPI request object
        resource_tenant_id: Tenant ID of the resource being accessed
        required_permission: Optional specific permission to check
        
    Returns:
        User context if access is allowed
        
    Raises:
        HTTPException: If access is denied
    """
    try:
        user_context = get_user_context(request)
        user_role = user_context["user_role"]
        user_tenant_id = user_context["tenant_id"]
        
        # Super admins can access any tenant's resources
        if user_role == "super_admin":
            logger.debug(f"Super admin {user_context['user_id']} accessing resource from tenant {resource_tenant_id}")
            return user_context
        
        # Regular users can only access their own tenant's resources
        if user_tenant_id != resource_tenant_id:
            logger.warning(
                f"Cross-tenant access denied: user {user_context['user_id']} from tenant {user_tenant_id} "
                f"attempted to access resource from tenant {resource_tenant_id}"
            )
            # Return 404 instead of 403 to prevent information disclosure
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resource not found"
            )
        
        # Check specific permission if provided
        if required_permission:
            has_permission = False
            if required_permission == "read":
                has_permission = ProjectPermissions.can_read(user_role)
            elif required_permission == "create":
                has_permission = ProjectPermissions.can_create(user_role)
            elif required_permission == "update":
                has_permission = ProjectPermissions.can_update(user_role)
            elif required_permission == "delete":
                has_permission = ProjectPermissions.can_delete(user_role)
            
            if not has_permission:
                logger.warning(
                    f"Permission denied: user {user_context['user_id']} with role {user_role} "
                    f"attempted {required_permission} operation"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Insufficient permissions for {required_permission} operation"
                )
        
        logger.debug(f"Resource access validated for user {user_context['user_id']}")
        return user_context
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Resource access validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Access validation failed"
        )


def log_authorization_event(
    user_id: str,
    user_role: str,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    tenant_id: Optional[str] = None,
    success: bool = True,
    reason: Optional[str] = None
):
    """
    Log authorization events for audit purposes.
    
    Args:
        user_id: ID of the user performing the action
        user_role: Role of the user
        action: Action being performed (create, read, update, delete)
        resource_type: Type of resource (project, user_story, test_case)
        resource_id: Optional ID of the specific resource
        tenant_id: Optional tenant ID
        success: Whether the authorization was successful
        reason: Optional reason for failure
    """
    log_level = logging.INFO if success else logging.WARNING
    
    log_message = (
        f"Authorization {('SUCCESS' if success else 'FAILURE')}: "
        f"user={user_id}, role={user_role}, action={action}, "
        f"resource_type={resource_type}"
    )
    
    if resource_id:
        log_message += f", resource_id={resource_id}"
    
    if tenant_id:
        log_message += f", tenant_id={tenant_id}"
    
    if not success and reason:
        log_message += f", reason={reason}"
    
    logger.log(log_level, log_message)