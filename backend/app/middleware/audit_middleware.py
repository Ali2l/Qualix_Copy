"""
Audit Logging Middleware
Captures key actions for compliance and activity tracking.
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse
from typing import Callable, Dict, Any, Optional
import time
import json
import logging
from app.services.mongodb_activity_log_service import MongoDBActivityLogService
from app.db.tenant_router import get_tenant_db_from_request

logger = logging.getLogger(__name__)


class AuditLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to automatically log key actions for audit/compliance purposes.
    """
    
    # Define which endpoints and methods should be audited
    AUDIT_PATTERNS = {
        # User management actions
        "POST:/api/v1/users": "user.create",
        "PUT:/api/v1/users": "user.update", 
        "DELETE:/api/v1/users": "user.delete",
        "POST:/api/v1/tenant-users": "user.create",
        "PUT:/api/v1/tenant-users": "user.update",
        "DELETE:/api/v1/tenant-users": "user.delete",
        
        # Test case actions
        "POST:/api/v1/generation/jobs": "testcase.generate",
        "PUT:/api/v1/generation/test-cases": "testcase.approve",
        "POST:/api/v1/test-cases": "testcase.create",
        "PUT:/api/v1/test-cases": "testcase.update",
        "DELETE:/api/v1/test-cases": "testcase.delete",
        
        # Settings and configuration
        "PUT:/api/v1/settings": "settings.update",
        "DELETE:/api/v1/settings": "settings.delete",
        
        # Integration actions
        "POST:/api/v1/integrations": "integration.connect",
        "PUT:/api/v1/integrations": "integration.update",
        "DELETE:/api/v1/integrations": "integration.disconnect",
        
        # Admin actions
        "POST:/api/v1/admin/tenants": "tenant.create",
        "PUT:/api/v1/admin/tenants": "tenant.update",
        "DELETE:/api/v1/admin/tenants": "tenant.delete",
        
        # Authentication events
        "POST:/api/v1/auth/login": "auth.login",
        "POST:/api/v1/auth/logout": "auth.logout",
        "POST:/api/v1/auth/password-change": "auth.password_change",
    }

    def __init__(self, app, enable_audit: bool = True):
        super().__init__(app)
        self.enable_audit = enable_audit

    async def dispatch(self, request: Request, call_next: Callable) -> StarletteResponse:
        if not self.enable_audit:
            return await call_next(request)

        # Start timing the request
        start_time = time.time()
        
        # Store original request body for audit logging
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                # Re-populate request body for downstream handlers
                request._body = body
            except Exception:
                pass

        # Process the request
        response = await call_next(request)
        
        # Check if this endpoint should be audited
        audit_action = self._should_audit(request.method, str(request.url.path))
        
        if audit_action and response.status_code < 400:
            # Only log successful actions for audit
            await self._log_audit_event(
                request=request,
                response=response,
                action=audit_action,
                request_body=body,
                processing_time=time.time() - start_time
            )
        
        return response

    def _should_audit(self, method: str, path: str) -> Optional[str]:
        """
        Determine if the request should be audited and return the action name.
        
        Args:
            method: HTTP method
            path: Request path
            
        Returns:
            Action name if should be audited, None otherwise
        """
        # Normalize path by removing trailing slashes and query params
        normalized_path = path.rstrip('/').split('?')[0]
        
        # Check exact matches first
        key = f"{method}:{normalized_path}"
        if key in self.AUDIT_PATTERNS:
            return self.AUDIT_PATTERNS[key]
        
        # Check pattern matches for parameterized paths
        for pattern, action in self.AUDIT_PATTERNS.items():
            pattern_method, pattern_path = pattern.split(':', 1)
            if method == pattern_method:
                # Simple wildcard matching for paths with IDs
                if self._path_matches_pattern(normalized_path, pattern_path):
                    return action
        
        return None

    def _path_matches_pattern(self, path: str, pattern: str) -> bool:
        """
        Match path against pattern with simple wildcard support.
        
        Args:
            path: Actual request path
            pattern: Pattern with potential wildcards
            
        Returns:
            True if path matches pattern
        """
        path_parts = path.split('/')
        pattern_parts = pattern.split('/')
        
        if len(path_parts) != len(pattern_parts):
            return False
        
        for path_part, pattern_part in zip(path_parts, pattern_parts):
            if pattern_part.startswith('{') and pattern_part.endswith('}'):
                # This is a path parameter, skip validation
                continue
            elif path_part != pattern_part:
                return False
        
        return True

    async def _log_audit_event(
        self,
        request: Request,
        response: Response,
        action: str,
        request_body: Optional[bytes],
        processing_time: float
    ):
        """
        Log the audit event asynchronously.
        
        Args:
            request: FastAPI request object
            response: FastAPI response object  
            action: Action being performed
            request_body: Request body bytes
            processing_time: Time taken to process request
        """
        try:
            # Extract user information from request state
            user_info = getattr(request.state, 'user_info', {})
            tenant_info = getattr(request.state, 'tenant_info', {})
            
            if not user_info:
                # Skip audit logging if no user context (public endpoints)
                return

            # Get tenant database for audit logging
            try:
                tenant_db = await get_tenant_db_from_request(request)
                audit_service = MongoDBActivityLogService(tenant_db)
            except Exception as e:
                logger.warning(f"Could not get tenant DB for audit logging: {e}")
                return

            # Parse request body for metadata
            metadata = await self._extract_metadata(request, request_body, action)
            
            # Add response information
            metadata.update({
                "response_status": response.status_code,
                "processing_time_ms": round(processing_time * 1000, 2),
                "request_method": request.method,
                "request_path": str(request.url.path)
            })

            # Extract entity information from the request
            entity_type, entity_id = self._extract_entity_info(request, action, metadata)

            # Get client information
            client_ip = self._get_client_ip(request)
            user_agent = request.headers.get("user-agent", "")

            # Log the audit event
            await audit_service.log_activity(
                actor_id=user_info.get('uid', ''),
                actor_email=user_info.get('email', ''),
                actor_role=user_info.get('role', ''),
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                tenant_id=tenant_info.get('tenant_id', ''),
                metadata=metadata,
                ip_address=client_ip,
                user_agent=user_agent
            )

        except Exception as e:
            # Don't fail the main request if audit logging fails
            logger.error(f"Audit logging failed: {e}")

    async def _extract_metadata(
        self,
        request: Request,
        request_body: Optional[bytes],
        action: str
    ) -> Dict[str, Any]:
        """
        Extract relevant metadata from the request based on the action type.
        
        Args:
            request: FastAPI request object
            request_body: Request body bytes
            action: Action being performed
            
        Returns:
            Dictionary of metadata
        """
        metadata = {}
        
        # Parse JSON body if available
        if request_body:
            try:
                body_data = json.loads(request_body.decode('utf-8'))
                
                # Extract action-specific metadata
                if action.startswith('user.'):
                    metadata.update({
                        "user_email": body_data.get('email'),
                        "user_role": body_data.get('role'),
                        "user_status": body_data.get('status')
                    })
                elif action.startswith('testcase.'):
                    metadata.update({
                        "test_case_title": body_data.get('title'),
                        "test_case_status": body_data.get('status'),
                        "approval_status": body_data.get('approved')
                    })
                elif action.startswith('settings.'):
                    metadata.update({
                        "settings_changed": list(body_data.keys()) if isinstance(body_data, dict) else []
                    })
                elif action.startswith('integration.'):
                    metadata.update({
                        "integration_type": body_data.get('type'),
                        "integration_name": body_data.get('name')
                    })
                    
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
        
        # Add query parameters if relevant
        if request.query_params:
            metadata["query_params"] = dict(request.query_params)
        
        return metadata

    def _extract_entity_info(
        self,
        request: Request,
        action: str,
        metadata: Dict[str, Any]
    ) -> tuple[str, Optional[str]]:
        """
        Extract entity type and ID from the request.
        
        Args:
            request: FastAPI request object
            action: Action being performed
            metadata: Request metadata
            
        Returns:
            Tuple of (entity_type, entity_id)
        """
        path_parts = str(request.url.path).strip('/').split('/')
        
        # Determine entity type from action
        if action.startswith('user.'):
            entity_type = "user"
        elif action.startswith('testcase.'):
            entity_type = "test_case"
        elif action.startswith('settings.'):
            entity_type = "settings"
        elif action.startswith('integration.'):
            entity_type = "integration"
        elif action.startswith('tenant.'):
            entity_type = "tenant"
        elif action.startswith('auth.'):
            entity_type = "auth"
        else:
            entity_type = "unknown"
        
        # Try to extract entity ID from path
        entity_id = None
        if len(path_parts) > 3:
            # Look for ID-like patterns in path
            potential_id = path_parts[-1]
            if len(potential_id) > 10:  # Likely an ID
                entity_id = potential_id
        
        return entity_type, entity_id

    def _get_client_ip(self, request: Request) -> str:
        """
        Extract client IP address from request headers.
        
        Args:
            request: FastAPI request object
            
        Returns:
            Client IP address
        """
        # Check forwarded headers first (for reverse proxy setups)
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        forwarded = request.headers.get("x-forwarded")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        # Fall back to direct client IP
        if request.client:
            return request.client.host
        
        return "unknown"
