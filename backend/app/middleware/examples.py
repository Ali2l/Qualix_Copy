"""
Example usage of authentication and tenant middleware in route handlers.

This file demonstrates how to use the middleware components in FastAPI routes.
"""

from fastapi import APIRouter, Request, Depends
from .auth_middleware import get_current_user, require_role
from .tenant_middleware import get_tenant_context, get_tenant_filter, validate_tenant_access

# Example router
router = APIRouter()


@router.get("/protected-endpoint")
async def protected_endpoint(request: Request):
    """
    Example of a protected endpoint that requires authentication.
    The middleware automatically validates the JWT token.
    """
    user = get_current_user(request)
    tenant_context = get_tenant_context(request)
    
    return {
        "message": "Access granted",
        "user_id": user["uid"],
        "tenant_id": tenant_context["tenant_id"],
        "role": user["role"]
    }


@router.get("/admin-only")
@require_role("tenant_admin")
async def admin_only_endpoint(request: Request):
    """
    Example of an endpoint that requires tenant_admin role or higher.
    """
    user = get_current_user(request)
    return {
        "message": "Admin access granted",
        "user_role": user["role"]
    }


@router.get("/projects")
async def list_projects(request: Request):
    """
    Example of listing projects with tenant isolation.
    """
    # Get tenant filter for database queries
    tenant_filter = get_tenant_filter(request)
    
    # In a real implementation, you would use this filter with Firestore
    # projects = firestore_client.collection("projects").where(**tenant_filter).get()
    
    return {
        "message": "Projects listed with tenant isolation",
        "tenant_filter": tenant_filter
    }


@router.get("/projects/{project_id}")
async def get_project(project_id: str, request: Request):
    """
    Example of accessing a specific project with tenant validation.
    """
    # In a real implementation, you would fetch the project from Firestore
    # project = firestore_client.collection("projects").document(project_id).get()
    # project_data = project.to_dict()
    
    # Mock project data for example
    project_data = {
        "id": project_id,
        "name": "Example Project",
        "tenant_id": "tenant_123"
    }
    
    # Validate tenant access to the resource
    if not validate_tenant_access(request, project_data["tenant_id"]):
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Project belongs to different tenant."
        )
    
    return project_data


# Example of using the TenantIsolationMixin in a service class
from .tenant_middleware import TenantIsolationMixin

class ProjectService(TenantIsolationMixin):
    """
    Example service class using tenant isolation mixin.
    """
    
    def get_projects_query(self, tenant_id: str = None) -> dict:
        """
        Get Firestore query with tenant filter applied.
        """
        base_query = {"status": "active"}
        return self.add_tenant_filter(base_query, tenant_id)
    
    def validate_project_access(self, project: dict, allowed_tenant_id: str = None) -> bool:
        """
        Validate that a project belongs to the allowed tenant.
        """
        return self.validate_tenant_ownership(project, allowed_tenant_id)