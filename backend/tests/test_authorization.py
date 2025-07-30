"""
Unit tests for authorization decorators and functions.
"""

import pytest
import pytest_asyncio
from unittest.mock import Mock, patch
from fastapi import HTTPException, Request, status
from fastapi.testclient import TestClient

from app.middleware.authorization import (
    RoleHierarchy,
    ProjectPermissions,
    require_role,
    require_any_role,
    require_project_permission,
    require_tenant_admin,
    require_super_admin,
    get_user_context,
    validate_resource_access,
    log_authorization_event
)


class TestRoleHierarchy:
    """Test role hierarchy functionality."""
    
    def test_get_role_level(self):
        """Test role level retrieval."""
        assert RoleHierarchy.get_role_level("viewer") == 0
        assert RoleHierarchy.get_role_level("qa_engineer") == 1
        assert RoleHierarchy.get_role_level("project_manager") == 2
        assert RoleHierarchy.get_role_level("tenant_admin") == 3
        assert RoleHierarchy.get_role_level("super_admin") == 4
        assert RoleHierarchy.get_role_level("invalid_role") == 0
    
    def test_has_minimum_role(self):
        """Test minimum role checking."""
        # Test exact role match
        assert RoleHierarchy.has_minimum_role("project_manager", "project_manager")
        
        # Test higher role
        assert RoleHierarchy.has_minimum_role("tenant_admin", "project_manager")
        assert RoleHierarchy.has_minimum_role("super_admin", "viewer")
        
        # Test lower role
        assert not RoleHierarchy.has_minimum_role("viewer", "project_manager")
        assert not RoleHierarchy.has_minimum_role("qa_engineer", "tenant_admin")
        
        # Test invalid roles
        assert not RoleHierarchy.has_minimum_role("invalid", "project_manager")
        # When required role is invalid, it defaults to level 0, so project_manager (level 2) >= 0 is True
        assert RoleHierarchy.has_minimum_role("project_manager", "invalid")
    
    def test_is_valid_role(self):
        """Test role validation."""
        assert RoleHierarchy.is_valid_role("viewer")
        assert RoleHierarchy.is_valid_role("super_admin")
        assert not RoleHierarchy.is_valid_role("invalid_role")
        assert not RoleHierarchy.is_valid_role("")


class TestProjectPermissions:
    """Test project permission checking."""
    
    def test_can_read(self):
        """Test read permission checking."""
        assert ProjectPermissions.can_read("viewer")
        assert ProjectPermissions.can_read("qa_engineer")
        assert ProjectPermissions.can_read("project_manager")
        assert ProjectPermissions.can_read("tenant_admin")
        assert ProjectPermissions.can_read("super_admin")
        assert not ProjectPermissions.can_read("invalid_role")
    
    def test_can_create(self):
        """Test create permission checking."""
        assert not ProjectPermissions.can_create("viewer")
        assert not ProjectPermissions.can_create("qa_engineer")
        assert ProjectPermissions.can_create("project_manager")
        assert ProjectPermissions.can_create("tenant_admin")
        assert ProjectPermissions.can_create("super_admin")
        assert not ProjectPermissions.can_create("invalid_role")
    
    def test_can_update(self):
        """Test update permission checking."""
        assert not ProjectPermissions.can_update("viewer")
        assert not ProjectPermissions.can_update("qa_engineer")
        assert ProjectPermissions.can_update("project_manager")
        assert ProjectPermissions.can_update("tenant_admin")
        assert ProjectPermissions.can_update("super_admin")
        assert not ProjectPermissions.can_update("invalid_role")
    
    def test_can_delete(self):
        """Test delete permission checking."""
        assert not ProjectPermissions.can_delete("viewer")
        assert not ProjectPermissions.can_delete("qa_engineer")
        assert not ProjectPermissions.can_delete("project_manager")
        assert ProjectPermissions.can_delete("tenant_admin")
        assert ProjectPermissions.can_delete("super_admin")
        assert not ProjectPermissions.can_delete("invalid_role")


class TestGetUserContext:
    """Test user context extraction."""
    
    @patch('app.middleware.authorization.get_current_user')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_user_context_success(self, mock_get_tenant, mock_get_user):
        """Test successful user context extraction."""
        # Mock request
        request = Mock(spec=Request)
        
        # Mock user and tenant data
        mock_user = {
            "uid": "user123",
            "email": "test@example.com",
            "role": "project_manager"
        }
        mock_tenant = {
            "tenant_id": "tenant123",
            "user_role": "project_manager",
            "is_super_admin": False
        }
        
        mock_get_user.return_value = mock_user
        mock_get_tenant.return_value = mock_tenant
        
        # Test function
        result = get_user_context(request)
        
        # Verify result
        assert result["user"] == mock_user
        assert result["tenant"] == mock_tenant
        assert result["user_id"] == "user123"
        assert result["user_role"] == "project_manager"
        assert result["tenant_id"] == "tenant123"
        assert result["is_super_admin"] is False
    
    @patch('app.middleware.authorization.get_current_user')
    def test_get_user_context_failure(self, mock_get_user):
        """Test user context extraction failure."""
        # Mock request
        request = Mock(spec=Request)
        
        # Mock exception
        mock_get_user.side_effect = Exception("Auth failed")
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            get_user_context(request)
        
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


class TestRequireRoleDecorator:
    """Test require_role decorator."""
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_role_success(self, mock_get_context):
        """Test successful role authorization."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_role("project_manager")
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await test_endpoint(request)
        
        # Verify result
        assert result == {"success": True}
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_role_insufficient_permissions(self, mock_get_context):
        """Test insufficient role permissions."""
        # Mock user context with lower role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_role("project_manager")
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await test_endpoint(request)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "project_manager" in exc_info.value.detail
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_role_higher_role_allowed(self, mock_get_context):
        """Test that higher roles are allowed."""
        # Mock user context with higher role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "super_admin",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_role("project_manager")
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await test_endpoint(request)
        
        # Verify result
        assert result == {"success": True}


class TestRequireAnyRoleDecorator:
    """Test require_any_role decorator."""
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_any_role_success(self, mock_get_context):
        """Test successful any role authorization."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_any_role(["project_manager", "tenant_admin"])
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await test_endpoint(request)
        
        # Verify result
        assert result == {"success": True}
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_any_role_failure(self, mock_get_context):
        """Test any role authorization failure."""
        # Mock user context with unauthorized role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_any_role(["project_manager", "tenant_admin"])
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await test_endpoint(request)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN


class TestRequireProjectPermissionDecorator:
    """Test require_project_permission decorator."""
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_project_permission_read_success(self, mock_get_context):
        """Test successful read permission."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_project_permission("read")
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await test_endpoint(request)
        
        # Verify result
        assert result == {"success": True}
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_project_permission_create_failure(self, mock_get_context):
        """Test create permission failure."""
        # Mock user context with insufficient role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_project_permission("create")
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await test_endpoint(request)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "create" in exc_info.value.detail
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_project_permission_invalid_permission(self, mock_get_context):
        """Test invalid permission type."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_project_permission("invalid")
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await test_endpoint(request)
        
        assert exc_info.value.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


class TestValidateResourceAccess:
    """Test resource access validation."""
    
    @patch('app.middleware.authorization.get_user_context')
    def test_validate_resource_access_same_tenant(self, mock_get_context):
        """Test resource access validation for same tenant."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = validate_resource_access(request, "tenant123")
        
        # Verify result
        assert result["user_id"] == "user123"
        assert result["tenant_id"] == "tenant123"
    
    @patch('app.middleware.authorization.get_user_context')
    def test_validate_resource_access_super_admin(self, mock_get_context):
        """Test resource access validation for super admin."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "super_admin",
            "tenant_id": "tenant123",
            "is_super_admin": True
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function - super admin can access different tenant
        result = validate_resource_access(request, "tenant456")
        
        # Verify result
        assert result["user_id"] == "user123"
        assert result["user_role"] == "super_admin"
    
    @patch('app.middleware.authorization.get_user_context')
    def test_validate_resource_access_cross_tenant_denied(self, mock_get_context):
        """Test cross-tenant access denial."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            validate_resource_access(request, "tenant456")
        
        # Should return 404 to prevent information disclosure
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    @patch('app.middleware.authorization.get_user_context')
    def test_validate_resource_access_with_permission(self, mock_get_context):
        """Test resource access validation with specific permission."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function with create permission (should succeed)
        result = validate_resource_access(request, "tenant123", "create")
        
        # Verify result
        assert result["user_id"] == "user123"
    
    @patch('app.middleware.authorization.get_user_context')
    def test_validate_resource_access_insufficient_permission(self, mock_get_context):
        """Test resource access validation with insufficient permission."""
        # Mock user context with viewer role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function with create permission (should fail)
        with pytest.raises(HTTPException) as exc_info:
            validate_resource_access(request, "tenant123", "create")
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN


class TestConvenienceDecorators:
    """Test convenience decorators."""
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_tenant_admin(self, mock_get_context):
        """Test require_tenant_admin decorator."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "tenant_admin",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_tenant_admin()
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await test_endpoint(request)
        
        # Verify result
        assert result == {"success": True}
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_require_super_admin(self, mock_get_context):
        """Test require_super_admin decorator."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "super_admin",
            "tenant_id": "tenant123"
        }
        
        # Create decorated function
        @require_super_admin()
        async def test_endpoint(request: Request):
            return {"success": True}
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await test_endpoint(request)
        
        # Verify result
        assert result == {"success": True}


class TestLogAuthorizationEvent:
    """Test authorization event logging."""
    
    @patch('app.middleware.authorization.logger')
    def test_log_authorization_event_success(self, mock_logger):
        """Test successful authorization event logging."""
        log_authorization_event(
            user_id="user123",
            user_role="project_manager",
            action="create",
            resource_type="project",
            resource_id="proj123",
            tenant_id="tenant123",
            success=True
        )
        
        # Verify logging was called
        mock_logger.log.assert_called_once()
        args, kwargs = mock_logger.log.call_args
        
        # Check log level (INFO for success)
        assert args[0] == 20  # logging.INFO
        
        # Check log message contains expected information
        log_message = args[1]
        assert "Authorization SUCCESS" in log_message
        assert "user=user123" in log_message
        assert "role=project_manager" in log_message
        assert "action=create" in log_message
        assert "resource_type=project" in log_message
        assert "resource_id=proj123" in log_message
        assert "tenant_id=tenant123" in log_message
    
    @patch('app.middleware.authorization.logger')
    def test_log_authorization_event_failure(self, mock_logger):
        """Test failed authorization event logging."""
        log_authorization_event(
            user_id="user123",
            user_role="viewer",
            action="create",
            resource_type="project",
            success=False,
            reason="Insufficient permissions"
        )
        
        # Verify logging was called
        mock_logger.log.assert_called_once()
        args, kwargs = mock_logger.log.call_args
        
        # Check log level (WARNING for failure)
        assert args[0] == 30  # logging.WARNING
        
        # Check log message contains expected information
        log_message = args[1]
        assert "Authorization FAILURE" in log_message
        assert "user=user123" in log_message
        assert "role=viewer" in log_message
        assert "reason=Insufficient permissions" in log_message