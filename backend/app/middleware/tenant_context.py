"""
Tenant context middleware for multi-tenant isolation using database-per-tenant approach.

This middleware:
1. Extracts tenant slug from request hostname (subdomain)
2. Looks up tenant information in the master database
3. Sets tenant context in request state for downstream handlers
"""

import re
import logging
import os
from typing import Callable, Optional
from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

from ..db.tenant_router import tenant_router
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class TenantContextMiddleware(BaseHTTPMiddleware):
    """
    Middleware for extracting tenant context from request hostname and setting
    appropriate database connection in request state.
    """
    
    def __init__(self, app, base_domains=None):
        """
        Initialize tenant context middleware.
        
        Args:
            app: FastAPI application
            base_domains: List of base domains to extract tenant from (e.g., ["qualix.local", "qualix.com"])
        """
        super().__init__(app)
        self.base_domains = base_domains or ["qualix.local", "qualix.com"]
        # Compile regex patterns for each base domain
        self.domain_patterns = [
            re.compile(rf'^(?P<slug>[a-zA-Z0-9-]+)\.{re.escape(domain)}$')
            for domain in self.base_domains
        ]
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process the request, extract tenant information, and set context.
        
        Args:
            request: FastAPI request object
            call_next: Next request handler
            
        Returns:
            Response from the next handler
        """
        # Allow CORS preflight requests to pass through without tenant validation
        if request.method == "OPTIONS":
            return await call_next(request)

        # Skip tenant context for admin routes
        if request.url.path.startswith("/admin") or request.url.path.startswith("/api/v1/admin"):
            # Set master DB in request state for admin routes
            request.state.tenant_info = {
                "is_admin_route": True,
                "db_name": "qualix",  # Master database
                "tenant_id": None,    # No tenant for admin routes
            }
            # Also attach the master DB handle for admin routes
            try:
                request.state.db = tenant_router.get_master_db()
            except Exception as e:
                logger.exception(f"Failed to set master DB on request state: {e}")
            
            # Log admin access
            logger.info(f"Admin access: path={request.url.path}")
            return await call_next(request)
        
        # Skip tenant validation for public endpoints
        if self._is_public_endpoint(request.url.path):
            return await call_next(request)
        
        # Extract tenant slug from hostname
        host_header = request.headers.get("host", "")
        tenant_slug = self._extract_tenant_slug(host_header)
        
        # Log for debugging tenant extraction
        if request.url.path == "/api/v1/requests/access":
            logger.info(f"[TENANT_DEBUG] Access request endpoint called")
            logger.info(f"[TENANT_DEBUG] Host header: {host_header}")
            logger.info(f"[TENANT_DEBUG] Extracted tenant slug: {tenant_slug}")

        # Localhost fallback: allow header/query override for local development
        if not tenant_slug:
            base_host = host_header.split(":")[0] if host_header else ""
            if base_host in ("localhost", "127.0.0.1"):
                header_slug = (
                    request.headers.get("x-tenant-slug")
                    or request.headers.get("x-tenant")
                    or request.query_params.get("tenant")
                )
                if header_slug:
                    tenant_slug = header_slug

        # As a last resort for localhost testing, allow DEV_DEFAULT_TENANT_SLUG
        if not tenant_slug:
            tenant_slug = os.getenv("DEV_DEFAULT_TENANT_SLUG")
        
        if not tenant_slug:
            return Response(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=(
                    "Invalid or missing tenant. Use tenant subdomain (e.g., <slug>.qualix.local) "
                    "or in development provide 'X-Tenant-Slug' header or set DEV_DEFAULT_TENANT_SLUG."
                ),
            )
        
        try:
            # Get tenant info from master database
            tenant = await tenant_router.get_tenant_by_slug(tenant_slug)
            
            if not tenant:
                return Response(
                    status_code=status.HTTP_404_NOT_FOUND,
                    content=f"Tenant '{tenant_slug}' not found.",
                )
            
            # Ensure tenant has required fields
            if not tenant.get("slug") or not tenant.get("db_name"):
                logger.error(f"Invalid tenant data for slug '{tenant_slug}': {tenant}")
                return Response(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    content="Tenant configuration is invalid.",
                )
            
            # Set tenant info in request state
            request.state.tenant_info = {
                "tenant_id": str(tenant.get("_id")),
                "slug": tenant.get("slug"),
                "db_name": tenant.get("db_name"),
                "name": tenant.get("name", ""),
                "settings": tenant.get("settings", {}),
            }
            
            # Attach the tenant DB handle for downstream usage
            try:
                request.state.db = tenant_router.get_tenant_db(tenant.get("db_name"))
            except Exception as e:
                logger.exception(f"Failed to set tenant DB on request state: {e}")
            
            # Log tenant access
            logger.info(
                f"Tenant access: slug={tenant_slug}, "
                f"db={tenant.get('db_name')}, path={request.url.path}"
            )
            
            # Continue request processing
            return await call_next(request)
            
        except Exception as e:
            logger.exception(f"Error processing tenant context: {e}")
            return Response(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content="Error processing tenant context.",
            )
    
    def _extract_tenant_slug(self, host: str) -> Optional[str]:
        """
        Extract tenant slug from hostname.
        
        Args:
            host: Request hostname (e.g., "tenant1.qualix.com:8000")
            
        Returns:
            str or None: Extracted tenant slug or None if not found
        """
        if not host:
            return None
            
        # Remove port if present
        if ":" in host:
            host = host.split(":")[0]
        
        # Try to match against each domain pattern
        for pattern in self.domain_patterns:
            match = pattern.match(host)
            if match:
                return match.group("slug")
        
        return None
    
    def _is_public_endpoint(self, path: str) -> bool:
        """
        Check if the endpoint is public and doesn't require tenant context.
        
        Args:
            path: Request path
            
        Returns:
            bool: True if endpoint is public
        """
        public_paths = [
            "/",
            "/health",
            "/docs",
            "/openapi.json",
            "/redoc",
            "/api/v1/generation/models",
            "/api/v1/projects-simple",
            "/api/v1/dashboard/releases",
            "/api/v1/dashboard/metrics",
            "/api/v1/admin/dashboard/metrics",
            "/api/v1/admin/dashboard/tenants",
            "/api/v1/admin/tenants/",
            "/api/v1/admin/tenants"
            # NOTE: /api/v1/requests/access is NOT here - it needs tenant context!
        ]
        
        return (path in public_paths or
                path.startswith("/docs") or 
                path.startswith("/openapi"))
