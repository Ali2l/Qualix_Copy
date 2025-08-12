"""
Unit tests for the Firebase authentication middleware.
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi import HTTPException, Request
from starlette.datastructures import URL

from app.middleware.firebase_auth_middleware import (
    FirebaseAuthMiddleware, 
    get_current_user,
    require_role
)


class TestFirebaseAuthMiddleware:
    """Test cases for Firebase authentication middleware."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock FastAPI request."""
        request = MagicMock(spec=Request)
        request.url = MagicMock()
        request.url.path = "/api/projects"
        request.state = MagicMock()
        return request

    @pytest.fixture
    def auth_middleware(self):
        """Create an instance of the auth middleware."""
        return FirebaseAuthMiddleware()

    @patch('app.middleware.firebase_auth_middleware.verify_id_token')
    async def test_middleware_auth_success(self, mock_verify_token, auth_middleware, mock_request):
        """Test successful authentication through middleware."""
        # Mock token verification result
        mock_verify_token.return_value = {
            "uid": "test-user-123",
            "email": "user@example.com",
            "claims": {
                "tenant_id": "test-tenant",
                "role": "project_manager",
                "approved": True
            }
        }

        # Mock credentials extraction
        credentials = MagicMock()
        credentials.credentials = "valid-token-123"
        auth_middleware.security = AsyncMock(return_value=credentials)

        # Call the middleware
        await auth_middleware(mock_request)

        # Verify token verification was called
        mock_verify_token.assert_called_once_with("valid-token-123")

        # Check user info was attached to request state
        assert mock_request.state.user is not None
        assert mock_request.state.user["uid"] == "test-user-123"
        assert mock_request.state.user["email"] == "user@example.com"
        assert mock_request.state.user["role"] == "project_manager"
        assert mock_request.state.user["tenant_id"] == "test-tenant"
        assert mock_request.state.user["approved"] is True

    @patch('app.middleware.firebase_auth_middleware.verify_id_token')
    async def test_middleware_unapproved_user(self, mock_verify_token, auth_middleware, mock_request):
        """Test rejection of unapproved user for tenant routes."""
        # Mock token verification result with unapproved user
        mock_verify_token.return_value = {
            "uid": "test-user-123",
            "email": "user@example.com",
            "claims": {
                "tenant_id": "test-tenant",
                "role": "project_manager",
                "approved": False  # Unapproved user
            }
        }

        # Mock credentials extraction
        credentials = MagicMock()
        credentials.credentials = "valid-token-123"
        auth_middleware.security = AsyncMock(return_value=credentials)

        # Call should raise HTTPException for unapproved user
        with pytest.raises(HTTPException) as exc_info:
            await auth_middleware(mock_request)

        # Verify exception details
        assert exc_info.value.status_code == 403
        assert "not approved" in str(exc_info.value.detail).lower()

    async def test_middleware_public_endpoint(self, auth_middleware, mock_request):
        """Test skipping auth for public endpoints."""
        # Set a public path
        mock_request.url.path = "/health"
        
        # Mock the request handler
        mock_request.__await__ = AsyncMock(return_value=mock_request)
        
        # Call the middleware
        result = await auth_middleware(mock_request)
        
        # Verify auth was skipped (no user attached)
        assert not hasattr(mock_request.state, "user")
        assert result == mock_request

    async def test_middleware_missing_token(self, auth_middleware, mock_request):
        """Test rejection when token is missing."""
        # Mock no credentials
        auth_middleware.security = AsyncMock(return_value=None)
        
        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await auth_middleware(mock_request)
        
        # Verify exception details
        assert exc_info.value.status_code == 401
        assert "not provided" in str(exc_info.value.detail).lower()

    async def test_get_current_user_success(self, mock_request):
        """Test successful retrieval of current user."""
        # Set user in request state
        user_info = {
            "uid": "test-user-123",
            "email": "user@example.com",
            "role": "project_manager"
        }
        mock_request.state.user = user_info
        
        # Get current user
        result = get_current_user(mock_request)
        
        # Verify result
        assert result == user_info

    async def test_get_current_user_not_authenticated(self, mock_request):
        """Test error when user is not authenticated."""
        # No user in request state
        mock_request.state.user = None
        
        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(mock_request)
        
        # Verify exception details
        assert exc_info.value.status_code == 401
        assert "not authenticated" in str(exc_info.value.detail).lower()

    async def test_require_role_sufficient_permissions(self, mock_request):
        """Test role-based access control with sufficient permissions."""
        # Set admin user in request state
        mock_request.state.user = {
            "uid": "admin-user",
            "role": "super_admin"
        }
        
        # Create a decorated function
        decorated_func = require_role("tenant_admin")(AsyncMock())
        
        # Call the decorated function
        await decorated_func(mock_request)
        
        # Verify the original function was called (no exception)
        decorated_func.keywords["function"].assert_called_once_with(mock_request)

    async def test_require_role_insufficient_permissions(self, mock_request):
        """Test role-based access control with insufficient permissions."""
        # Set regular user in request state
        mock_request.state.user = {
            "uid": "regular-user",
            "role": "viewer"
        }
        
        # Create a decorated function requiring higher role
        decorated_func = require_role("tenant_admin")(AsyncMock())
        
        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await decorated_func(mock_request)
        
        # Verify exception details
        assert exc_info.value.status_code == 403
        assert "insufficient permissions" in str(exc_info.value.detail).lower()
