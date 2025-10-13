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
from ..services.permission_service import permission_service
# NOTE: Legacy tenant_middleware import retained for fallback only. The app
# primarily uses TenantContextMiddleware which sets `request.state.tenant_info`.
try:
    from .tenant_middleware import get_tenant_context as legacy_get_tenant_context  # type: ignore
except Exception:  # pragma: no cover - optional import
    legacy_get_tenant_context = None  # type: ignore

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
        "viewer": 1,
        "qa_engineer": 2,
        "project_manager": 3,
        "tenant_admin": 4,
        "super_admin": 5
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


class PermissionMatrix:
    """
    Define the permission matrix for role-based access control.
    Each permission maps to a list of roles that have that permission.
    """
    
    # Test Case Operations
    TESTCASE_READ = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    TESTCASE_CREATE = ["qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    TESTCASE_EDIT = ["qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    TESTCASE_DELETE = ["project_manager", "tenant_admin", "super_admin"]
    TESTCASE_GENERATE = ["qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    TESTCASE_APPROVE = ["qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    TESTCASE_REJECT = ["qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    
    # User Story Operations
    USERSTORY_READ = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    USERSTORY_CREATE = ["project_manager", "tenant_admin", "super_admin"]
    USERSTORY_EDIT = ["project_manager", "tenant_admin", "super_admin"]
    USERSTORY_DELETE = ["project_manager", "tenant_admin", "super_admin"]
    
    # Project Operations
    PROJECT_READ = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
    PROJECT_CREATE = ["project_manager", "tenant_admin", "super_admin"]
    PROJECT_EDIT = ["project_manager", "tenant_admin", "super_admin"]
    PROJECT_DELETE = ["project_manager", "tenant_admin", "super_admin"]
    
    # User Management Operations
    USER_READ = ["tenant_admin", "super_admin"]
    USER_WRITE = ["tenant_admin", "super_admin"]
    USER_CREATE = ["tenant_admin", "super_admin"]
    USER_EDIT = ["tenant_admin", "super_admin"]
    USER_DELETE = ["tenant_admin", "super_admin"]
    USER_INVITE = ["tenant_admin", "super_admin"]
    
    # Integration Operations
    INTEGRATION_READ = ["tenant_admin", "super_admin"]
    INTEGRATION_CREATE = ["tenant_admin", "super_admin"]
    INTEGRATION_EDIT = ["tenant_admin", "super_admin"]
    INTEGRATION_DELETE = ["tenant_admin", "super_admin"]
    
    # Settings Operations
    SETTINGS_READ = ["tenant_admin", "super_admin"]
    SETTINGS_EDIT = ["tenant_admin", "super_admin"]
    
    # Tenant Operations (super_admin only)
    TENANT_READ = ["super_admin"]
    TENANT_CREATE = ["super_admin"]
    TENANT_EDIT = ["super_admin"]
    TENANT_DELETE = ["super_admin"]
    
    # System Operations (super_admin only)
    SYSTEM_SETTINGS = ["super_admin"]
    SYSTEM_BACKUP = ["super_admin"]
    SYSTEM_RESTORE = ["super_admin"]
    AUDIT_LOGS = ["tenant_admin", "super_admin"]
    
    @classmethod
    def has_permission(cls, user_role: str, permission: str) -> bool:
        """
        Check if user role has specific permission.
        
        Args:
            user_role: User's role
            permission: Permission name (e.g., 'TESTCASE_CREATE')
            
        Returns:
            True if user has permission, False otherwise
        """
        permission_roles = getattr(cls, permission, [])
        return user_role in permission_roles
    
    @classmethod
    def get_user_permissions(cls, user_role: str) -> List[str]:
        """
        Get all permissions for a specific role.
        
        Args:
            user_role: User's role
            
        Returns:
            List of permission names the user has
        """
        permissions = []
        for attr_name in dir(cls):
            if attr_name.isupper() and not attr_name.startswith('_'):
                permission_roles = getattr(cls, attr_name, [])
                if user_role in permission_roles:
                    permissions.append(attr_name)
        return permissions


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

        # Prefer new tenant context set by TenantContextMiddleware
        tenant_info = getattr(request.state, "tenant_info", None)
        if tenant_info:
            tenant_ctx = {
                "tenant_id": tenant_info.get("tenant_id"),
                "slug": tenant_info.get("slug"),
                "db_name": tenant_info.get("db_name"),
                "name": tenant_info.get("name", ""),
            }
        else:
            # Fallback to legacy tenant middleware if available
            tenant_ctx = None
            try:
                if legacy_get_tenant_context is not None:
                    tenant_ctx = legacy_get_tenant_context(request)  # type: ignore
            except Exception:
                tenant_ctx = None

        # For non-super_admin users, tenant context must be present
        if not tenant_ctx and user.get("role") != "super_admin":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Tenant context not available"
            )

        return {
            "user": user,
            "tenant": tenant_ctx,
            "user_id": user["uid"],
            "user_role": user.get("role", "viewer"),
            "tenant_id": (tenant_ctx or {}).get("tenant_id"),
            "is_super_admin": user.get("role") == "super_admin"
        }
    except HTTPException:
        # Re-raise specific HTTP exceptions as-is
        raise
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


def require_permission(permission: str):
    """
    Decorator to require specific permission based on the PermissionMatrix.
    
    Args:
        permission: Required permission (e.g., 'TESTCASE_CREATE', 'PROJECT_READ')
        
    Returns:
        Decorator function
        
    Example:
        @require_permission("TESTCASE_GENERATE")
        async def generate_test_cases(request: Request):
            # Only qa_engineer+ can access
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            try:
                user_context = get_user_context(request)
                user_role = user_context["user_role"]
                
                # Check permission using PermissionMatrix
                if not PermissionMatrix.has_permission(user_role, permission):
                    log_authorization_event(
                        user_id=user_context['user_id'],
                        user_role=user_role,
                        action=permission,
                        resource_type="endpoint", 
                        tenant_id=user_context.get('tenant_id'),
                        success=False,
                        reason=f"Insufficient permissions for {permission}"
                    )
                    
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions. Required: {permission}"
                    )
                
                log_authorization_event(
                    user_id=user_context['user_id'],
                    user_role=user_role,
                    action=permission,
                    resource_type="endpoint",
                    tenant_id=user_context.get('tenant_id'), 
                    success=True
                )
                
                return await func(request, *args, **kwargs)
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Permission authorization error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Authorization check failed"
                )
        
        return wrapper
    return decorator


def require_project_permission(permission: str):
    """
    Legacy decorator for backward compatibility. Maps to new permission system.
    """
    permission_map = {
        "read": "PROJECT_READ",
        "create": "PROJECT_CREATE", 
        "update": "PROJECT_EDIT",
        "delete": "PROJECT_DELETE"
    }
    
    mapped_permission = permission_map.get(permission)
    if not mapped_permission:
        raise ValueError(f"Invalid project permission: {permission}")
    
    return require_permission(mapped_permission)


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
        required_permission: Optional specific permission to check (from PermissionMatrix)
        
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
        else:
            # Regular users can only access their own tenant's resources
            if user_tenant_id != resource_tenant_id:
                log_authorization_event(
                    user_id=user_context['user_id'],
                    user_role=user_role,
                    action="cross_tenant_access",
                    resource_type="resource",
                    tenant_id=user_tenant_id,
                    success=False,
                    reason=f"Attempted access to tenant {resource_tenant_id}"
                )
                # Return 404 instead of 403 to prevent information disclosure
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Resource not found"
                )
        
        # Check specific permission if provided
        if required_permission:
            if not PermissionMatrix.has_permission(user_role, required_permission):
                log_authorization_event(
                    user_id=user_context['user_id'],
                    user_role=user_role,
                    action=required_permission,
                    resource_type="resource",
                    tenant_id=user_context.get('tenant_id'),
                    success=False,
                    reason=f"Insufficient permissions for {required_permission}"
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


def require_tenant_context(func: Callable) -> Callable:
    """
    Decorator to ensure user is operating within their tenant context.
    Validates tenant isolation for non-super_admin users.
    """
    @wraps(func)
    async def wrapper(request: Request, *args, **kwargs):
        try:
            user_context = get_user_context(request)

            # Prefer new tenant context from request.state.tenant_info
            tenant_info = getattr(request.state, "tenant_info", None)
            if tenant_info:
                tenant_ctx = {"tenant_id": tenant_info.get("tenant_id")}
            else:
                tenant_ctx = None
                try:
                    if legacy_get_tenant_context is not None:
                        tenant_ctx = legacy_get_tenant_context(request)  # type: ignore
                except Exception:
                    tenant_ctx = None

            # Validate tenant context matches user for non-super admins
            if user_context["user_role"] != "super_admin":
                if not tenant_ctx or user_context["tenant_id"] != tenant_ctx.get("tenant_id"):
                    log_authorization_event(
                        user_id=user_context['user_id'],
                        user_role=user_context["user_role"],
                        action="tenant_context_mismatch",
                        resource_type="tenant",
                        tenant_id=user_context.get("tenant_id"),
                        success=False,
                        reason=f"Attempted access to tenant {(tenant_ctx or {}).get('tenant_id')}"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Resource not found"
                    )

            return await func(request, *args, **kwargs)

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Tenant context validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Tenant validation failed"
            )
    
    return wrapper


def check_user_permissions(user_role: str) -> dict:
    """
    Get comprehensive permission report for a user role.
    
    Args:
        user_role: User's role
        
    Returns:
        Dictionary with permission categories and allowed actions
    """
    permissions = PermissionMatrix.get_user_permissions(user_role)
    
    return {
        "role": user_role,
        "role_level": RoleHierarchy.get_role_level(user_role),
        "permissions": permissions,
        "capabilities": {
            "can_generate_testcases": PermissionMatrix.has_permission(user_role, "TESTCASE_GENERATE"),
            "can_approve_testcases": PermissionMatrix.has_permission(user_role, "TESTCASE_APPROVE"),
            "can_manage_projects": PermissionMatrix.has_permission(user_role, "PROJECT_CREATE"),
            "can_manage_users": PermissionMatrix.has_permission(user_role, "USER_CREATE"),
            "can_manage_integrations": PermissionMatrix.has_permission(user_role, "INTEGRATION_CREATE"),
            "can_access_settings": PermissionMatrix.has_permission(user_role, "SETTINGS_READ"),
            "can_manage_tenants": PermissionMatrix.has_permission(user_role, "TENANT_READ"),
            "can_view_audit_logs": PermissionMatrix.has_permission(user_role, "AUDIT_LOGS"),
            "is_read_only": user_role == "viewer"
        }
    }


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


def require_granular_permission(permission: str):
    """
    Decorator to require specific granular permission using the new permission system.
    
    This decorator uses the PermissionService to check resolved permissions
    (role defaults + individual overrides) for fine-grained access control.
    
    Args:
        permission: Required permission (e.g., 'dashboard', 'generate_tests', 'manage_users')
        
    Returns:
        Decorator function
        
    Example:
        @require_granular_permission("manage_users")
        async def create_user(request: Request):
            # Only users with manage_users permission can access
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            try:
                user_context = get_user_context(request)
                user_id = user_context["user_id"]
                user_role = user_context["user_role"]
                
                # Check granular permission using PermissionService
                has_perm = await permission_service.has_permission(request, user_id, permission)
                
                if not has_perm:
                    log_authorization_event(
                        user_id=user_id,
                        user_role=user_role,
                        action=f"granular_permission_{permission}",
                        resource_type="endpoint", 
                        tenant_id=user_context.get('tenant_id'),
                        success=False,
                        reason=f"User lacks granular permission: {permission}"
                    )
                    
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions. Required: {permission}"
                    )
                
                log_authorization_event(
                    user_id=user_id,
                    user_role=user_role,
                    action=f"granular_permission_{permission}",
                    resource_type="endpoint",
                    tenant_id=user_context.get('tenant_id'), 
                    success=True
                )
                
                return await func(request, *args, **kwargs)
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Granular permission authorization error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Authorization check failed"
                )
        
        return wrapper
    return decorator


async def check_granular_permission(request: Request, user_id: str, permission: str) -> bool:
    """
    Utility function to check granular permission for a user.
    
    Args:
        request: FastAPI request object
        user_id: User's Firebase UID
        permission: Permission to check
        
    Returns:
        True if user has permission, False otherwise
    """
    try:
        return await permission_service.has_permission(request, user_id, permission)
    except Exception as e:
        logger.error(f"Error checking granular permission {permission} for user {user_id}: {e}")
        return False


async def get_user_granular_permissions(request: Request, user_id: str) -> dict:
    """
    Get all resolved granular permissions for a user.
    
    Args:
        request: FastAPI request object
        user_id: User's Firebase UID
        
    Returns:
        Dictionary of permission name -> boolean value
    """
    try:
        return await permission_service.get_user_permissions(request, user_id)
    except Exception as e:
        logger.error(f"Error getting granular permissions for user {user_id}: {e}")
        return {}