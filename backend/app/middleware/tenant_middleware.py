"""
Tenant middleware for multi-tenant isolation and context management.
"""
from typing import Optional
from fastapi import HTTPException, Request, status
import logging

logger = logging.getLogger(__name__)


class TenantMiddleware:
    """Middleware for handling multi-tenant isolation and context."""
    
    async def __call__(self, request: Request):
        """
        Extract and validate tenant context from authenticated user.
        
        Args:
            request: FastAPI request object
            
        Raises:
            HTTPException: If tenant context is invalid or missing
        """
        # Skip tenant validation for public endpoints
        if self._is_public_endpoint(request.url.path):
            return
            
        # Get user context from auth middleware
        user = getattr(request.state, "user", None)
        
        if not user:
            # Auth middleware should have handled this, but double-check
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User authentication required for tenant access"
            )
        
        # Extract tenant information
        tenant_id = user.get("tenant_id")
        user_role = user.get("role", "viewer")
        
        # Validate tenant context
        if not tenant_id and user_role != "super_admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tenant context required. User must be assigned to a tenant."
            )
        
        # Create tenant context
        tenant_context = {
            "tenant_id": tenant_id,
            "user_role": user_role,
            "is_super_admin": user_role == "super_admin",
            "can_access_all_tenants": user_role == "super_admin"
        }
        
        # Store tenant context in request state
        request.state.tenant = tenant_context
        
        # Log tenant access for audit purposes
        logger.info(
            f"Tenant access: user={user.get('uid')}, tenant={tenant_id}, "
            f"role={user_role}, path={request.url.path}"
        )
    
    def _is_public_endpoint(self, path: str) -> bool:
        """
        Check if the endpoint is public and doesn't require tenant context.
        
        Args:
            path: Request path
            
        Returns:
            True if endpoint is public, False otherwise
        """
        public_paths = [
            "/",
            "/health",
            "/docs",
            "/openapi.json",
            "/redoc"
        ]
        
        return path in public_paths or path.startswith("/docs") or path.startswith("/openapi")


def get_tenant_context(request: Request) -> dict:
    """
    Get current tenant context from request state.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Tenant context dictionary
        
    Raises:
        HTTPException: If tenant context is not available
    """
    if not hasattr(request.state, "tenant") or request.state.tenant is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant context not available"
        )
    
    return request.state.tenant


def get_tenant_filter(request: Request) -> dict:
    """
    Get Firestore query filter for tenant isolation.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Dictionary with tenant filter for Firestore queries
    """
    tenant_context = get_tenant_context(request)
    
    # Super admins can access all tenants if no specific tenant is requested
    if tenant_context["is_super_admin"]:
        # Check if a specific tenant is requested via query parameter
        tenant_param = request.query_params.get("tenant_id")
        if tenant_param:
            return {"tenant_id": tenant_param}
        else:
            # Return empty filter to allow access to all tenants
            return {}
    
    # Regular users are restricted to their tenant
    return {"tenant_id": tenant_context["tenant_id"]}


def validate_tenant_access(request: Request, resource_tenant_id: str) -> bool:
    """
    Validate if the current user can access a resource from a specific tenant.
    
    Args:
        request: FastAPI request object
        resource_tenant_id: Tenant ID of the resource being accessed
        
    Returns:
        True if access is allowed, False otherwise
    """
    tenant_context = get_tenant_context(request)
    
    # Super admins can access any tenant
    if tenant_context["is_super_admin"]:
        return True
    
    # Regular users can only access their own tenant's resources
    return tenant_context["tenant_id"] == resource_tenant_id


def require_tenant_access(resource_tenant_id: str):
    """
    Decorator to validate tenant access for specific resources.
    
    Args:
        resource_tenant_id: Tenant ID of the resource
        
    Returns:
        Decorator function
    """
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            if not validate_tenant_access(request, resource_tenant_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied. Resource belongs to different tenant."
                )
            
            return await func(request, *args, **kwargs)
        
        return wrapper
    return decorator


class TenantIsolationMixin:
    """
    Mixin class to add tenant isolation capabilities to service classes.
    """
    
    def add_tenant_filter(self, query_dict: dict, tenant_id: Optional[str]) -> dict:
        """
        Add tenant filter to Firestore query.
        
        Args:
            query_dict: Base query dictionary
            tenant_id: Tenant ID to filter by (None for super admin access)
            
        Returns:
            Query dictionary with tenant filter applied
        """
        if tenant_id:
            query_dict["tenant_id"] = tenant_id
        
        return query_dict
    
    def validate_tenant_ownership(self, resource: dict, allowed_tenant_id: Optional[str]) -> bool:
        """
        Validate that a resource belongs to the allowed tenant.
        
        Args:
            resource: Resource dictionary with tenant_id field
            allowed_tenant_id: Allowed tenant ID (None for super admin)
            
        Returns:
            True if resource belongs to allowed tenant, False otherwise
        """
        if allowed_tenant_id is None:
            # Super admin access - allow any tenant
            return True
        
        resource_tenant_id = resource.get("tenant_id")
        return resource_tenant_id == allowed_tenant_id