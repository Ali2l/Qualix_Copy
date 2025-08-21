"""
Unit tests for RBAC authorization system.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi import HTTPException, Request, status
from app.middleware.authorization import (
    PermissionMatrix,
    RoleHierarchy,
    require_permission,
    require_role,
    require_any_role,
    require_tenant_context,
    validate_resource_access,
    check_user_permissions
)


class TestPermissionMatrix:
    """Test the PermissionMatrix class."""
    
    def test_viewer_permissions(self):
        """Test viewer role has only read permissions."""
        permissions = PermissionMatrix.get_user_permissions("viewer")
        
        # Viewer should have read permissions
        assert "TESTCASE_READ" in permissions
        assert "PROJECT_READ" in permissions
        assert "USERSTORY_READ" in permissions
        
        # Viewer should NOT have write permissions
        assert "TESTCASE_CREATE" not in permissions
        assert "PROJECT_CREATE" not in permissions
        assert "USER_CREATE" not in permissions
        
    def test_qa_engineer_permissions(self):
        """Test qa_engineer role has test case generation and approval permissions."""
        permissions = PermissionMatrix.get_user_permissions("qa_engineer")
        
        # QA engineer should have test case management
        assert "TESTCASE_READ" in permissions
        assert "TESTCASE_CREATE" in permissions
        assert "TESTCASE_GENERATE" in permissions
        assert "TESTCASE_APPROVE" in permissions
        assert "TESTCASE_REJECT" in permissions
        
        # Should NOT have user management
        assert "USER_CREATE" not in permissions
        assert "USER_DELETE" not in permissions
        
    def test_project_manager_permissions(self):
        """Test project_manager role has project and story management."""
        permissions = PermissionMatrix.get_user_permissions("project_manager")
        
        # Project manager should have project management
        assert "PROJECT_READ" in permissions
        assert "PROJECT_CREATE" in permissions
        assert "PROJECT_EDIT" in permissions
        assert "PROJECT_DELETE" in permissions
        
        # Should have story management
        assert "USERSTORY_CREATE" in permissions
        assert "USERSTORY_EDIT" in permissions
        
        # Should NOT have tenant management
        assert "TENANT_CREATE" not in permissions
        
    def test_tenant_admin_permissions(self):
        """Test tenant_admin role has tenant-level admin permissions."""
        permissions = PermissionMatrix.get_user_permissions("tenant_admin")
        
        # Tenant admin should have user management
        assert "USER_READ" in permissions
        assert "USER_CREATE" in permissions
        assert "USER_EDIT" in permissions
        assert "USER_DELETE" in permissions
        
        # Should have settings management
        assert "SETTINGS_READ" in permissions
        assert "SETTINGS_EDIT" in permissions
        
        # Should NOT have cross-tenant access
        assert "TENANT_CREATE" not in permissions
        assert "TENANT_DELETE" not in permissions
        
    def test_super_admin_permissions(self):
        """Test super_admin role has all permissions."""
        permissions = PermissionMatrix.get_user_permissions("super_admin")
        
        # Super admin should have all permissions
        assert "TENANT_CREATE" in permissions
        assert "TENANT_DELETE" in permissions
        assert "SYSTEM_BACKUP" in permissions
        assert "SYSTEM_RESTORE" in permissions
        assert "AUDIT_LOGS" in permissions
        
    def test_has_permission_method(self):
        """Test the has_permission method."""
        # Viewer should have read permission
        assert PermissionMatrix.has_permission("viewer", "TESTCASE_READ")
        
        # Viewer should NOT have create permission
        assert not PermissionMatrix.has_permission("viewer", "TESTCASE_CREATE")
        
        # Super admin should have all permissions
        assert PermissionMatrix.has_permission("super_admin", "TENANT_DELETE")
        
        # Invalid role should return False
        assert not PermissionMatrix.has_permission("invalid_role", "TESTCASE_READ")
        
        # Invalid permission should return False
        assert not PermissionMatrix.has_permission("viewer", "INVALID_PERMISSION")


class TestRoleHierarchy:
    """Test the RoleHierarchy class."""
    
    def test_role_levels(self):
        """Test role hierarchy levels."""
        assert RoleHierarchy.get_role_level("viewer") == 1
        assert RoleHierarchy.get_role_level("qa_engineer") == 2
        assert RoleHierarchy.get_role_level("project_manager") == 3
        assert RoleHierarchy.get_role_level("tenant_admin") == 4
        assert RoleHierarchy.get_role_level("super_admin") == 5
        
    def test_has_minimum_role(self):
        """Test minimum role requirements."""
        # Super admin has all minimum roles
        assert RoleHierarchy.has_minimum_role("super_admin", "viewer")
        assert RoleHierarchy.has_minimum_role("super_admin", "tenant_admin")
        
        # Project manager has viewer and qa_engineer minimum
        assert RoleHierarchy.has_minimum_role("project_manager", "viewer")
        assert RoleHierarchy.has_minimum_role("project_manager", "qa_engineer")
        
        # Viewer does NOT have higher role minimums
        assert not RoleHierarchy.has_minimum_role("viewer", "qa_engineer")
        assert not RoleHierarchy.has_minimum_role("viewer", "project_manager")


class TestAuthorizationDecorators:
    """Test authorization decorators."""
    
    @pytest.fixture
    def mock_request(self):
        """Create a mock request with user context."""
        request = Mock(spec=Request)
        request.state = Mock()
        request.state.user_context = {
            "user_id": "test_user",
            "user_role": "qa_engineer",
            "tenant_id": "test_tenant"
        }
        request.state.tenant_info = {
            "tenant_id": "test_tenant"
        }
        return request
    
    @pytest.mark.asyncio
    async def test_require_permission_success(self, mock_request):
        """Test require_permission decorator allows valid permission."""
        
        @require_permission("TESTCASE_CREATE")
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",
                "tenant_id": "test_tenant"
            }
            
            with patch('app.middleware.authorization.log_authorization_event'):
                result = await test_endpoint(mock_request)
                assert result == {"status": "success"}
    
    @pytest.mark.asyncio
    async def test_require_permission_denied(self, mock_request):
        """Test require_permission decorator denies invalid permission."""
        
        @require_permission("USER_CREATE")
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "viewer",  # Viewer can't create users
                "tenant_id": "test_tenant"
            }
            
            with patch('app.middleware.authorization.log_authorization_event'):
                with pytest.raises(HTTPException) as exc_info:
                    await test_endpoint(mock_request)
                
                assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
                assert "Insufficient permissions" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_require_role_success(self, mock_request):
        """Test require_role decorator allows valid role."""
        
        @require_role("qa_engineer")
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "project_manager",  # Higher than qa_engineer
                "tenant_id": "test_tenant"
            }
            
            result = await test_endpoint(mock_request)
            assert result == {"status": "success"}
    
    @pytest.mark.asyncio
    async def test_require_role_denied(self, mock_request):
        """Test require_role decorator denies insufficient role."""
        
        @require_role("tenant_admin")
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",  # Lower than tenant_admin
                "tenant_id": "test_tenant"
            }
            
            with pytest.raises(HTTPException) as exc_info:
                await test_endpoint(mock_request)
            
            assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    
    @pytest.mark.asyncio
    async def test_require_any_role_success(self, mock_request):
        """Test require_any_role decorator allows one of multiple roles."""
        
        @require_any_role(["qa_engineer", "project_manager"])
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",
                "tenant_id": "test_tenant"
            }
            
            result = await test_endpoint(mock_request)
            assert result == {"status": "success"}
    
    @pytest.mark.asyncio
    async def test_require_tenant_context_success(self, mock_request):
        """Test require_tenant_context allows same tenant access."""
        
        @require_tenant_context
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",
                "tenant_id": "test_tenant"
            }
            
            with patch('app.middleware.authorization.get_tenant_context') as mock_get_tenant:
                mock_get_tenant.return_value = {
                    "tenant_id": "test_tenant"
                }
                
                result = await test_endpoint(mock_request)
                assert result == {"status": "success"}
    
    @pytest.mark.asyncio
    async def test_require_tenant_context_cross_tenant_denied(self, mock_request):
        """Test require_tenant_context denies cross-tenant access."""
        
        @require_tenant_context
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",
                "tenant_id": "tenant_a"
            }
            
            with patch('app.middleware.authorization.get_tenant_context') as mock_get_tenant:
                mock_get_tenant.return_value = {
                    "tenant_id": "tenant_b"  # Different tenant
                }
                
                with patch('app.middleware.authorization.log_authorization_event'):
                    with pytest.raises(HTTPException) as exc_info:
                        await test_endpoint(mock_request)
                    
                    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_require_tenant_context_super_admin_allowed(self, mock_request):
        """Test require_tenant_context allows super_admin cross-tenant access."""
        
        @require_tenant_context
        async def test_endpoint(request: Request):
            return {"status": "success"}
        
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "super_admin",
                "tenant_id": "tenant_a"
            }
            
            with patch('app.middleware.authorization.get_tenant_context') as mock_get_tenant:
                mock_get_tenant.return_value = {
                    "tenant_id": "tenant_b"  # Different tenant
                }
                
                result = await test_endpoint(mock_request)
                assert result == {"status": "success"}


class TestResourceAccessValidation:
    """Test resource access validation."""
    
    @pytest.fixture
    def mock_request(self):
        """Create a mock request."""
        request = Mock(spec=Request)
        return request
    
    def test_validate_resource_access_same_tenant(self, mock_request):
        """Test resource access validation for same tenant."""
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",
                "tenant_id": "test_tenant"
            }
            
            result = validate_resource_access(
                mock_request,
                "test_tenant",
                "TESTCASE_READ"
            )
            
            assert result["user_id"] == "test_user"
    
    def test_validate_resource_access_cross_tenant_denied(self, mock_request):
        """Test resource access validation denies cross-tenant access."""
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "qa_engineer",
                "tenant_id": "tenant_a"
            }
            
            with patch('app.middleware.authorization.log_authorization_event'):
                with pytest.raises(HTTPException) as exc_info:
                    validate_resource_access(
                        mock_request,
                        "tenant_b",  # Different tenant
                        "TESTCASE_READ"
                    )
                
                assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    
    def test_validate_resource_access_super_admin_allowed(self, mock_request):
        """Test resource access validation allows super_admin cross-tenant."""
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "super_user",
                "user_role": "super_admin",
                "tenant_id": "tenant_a"
            }
            
            result = validate_resource_access(
                mock_request,
                "tenant_b",  # Different tenant
                "TESTCASE_READ"
            )
            
            assert result["user_id"] == "super_user"
    
    def test_validate_resource_access_permission_denied(self, mock_request):
        """Test resource access validation denies insufficient permissions."""
        with patch('app.middleware.authorization.get_user_context') as mock_get_user:
            mock_get_user.return_value = {
                "user_id": "test_user",
                "user_role": "viewer",
                "tenant_id": "test_tenant"
            }
            
            with patch('app.middleware.authorization.log_authorization_event'):
                with pytest.raises(HTTPException) as exc_info:
                    validate_resource_access(
                        mock_request,
                        "test_tenant",
                        "TESTCASE_CREATE"  # Viewer can't create
                    )
                
                assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN


class TestUserPermissionCheck:
    """Test user permission check utility."""
    
    def test_check_user_permissions_viewer(self):
        """Test permission check for viewer role."""
        result = check_user_permissions("viewer")
        
        assert result["role"] == "viewer"
        assert result["role_level"] == 1
        assert result["capabilities"]["is_read_only"] is True
        assert result["capabilities"]["can_generate_testcases"] is False
        assert result["capabilities"]["can_manage_users"] is False
    
    def test_check_user_permissions_qa_engineer(self):
        """Test permission check for qa_engineer role."""
        result = check_user_permissions("qa_engineer")
        
        assert result["role"] == "qa_engineer"
        assert result["role_level"] == 2
        assert result["capabilities"]["can_generate_testcases"] is True
        assert result["capabilities"]["can_approve_testcases"] is True
        assert result["capabilities"]["can_manage_users"] is False
    
    def test_check_user_permissions_tenant_admin(self):
        """Test permission check for tenant_admin role."""
        result = check_user_permissions("tenant_admin")
        
        assert result["role"] == "tenant_admin"
        assert result["role_level"] == 4
        assert result["capabilities"]["can_manage_users"] is True
        assert result["capabilities"]["can_access_settings"] is True
        assert result["capabilities"]["can_manage_tenants"] is False
    
    def test_check_user_permissions_super_admin(self):
        """Test permission check for super_admin role."""
        result = check_user_permissions("super_admin")
        
        assert result["role"] == "super_admin"
        assert result["role_level"] == 5
        assert result["capabilities"]["can_manage_tenants"] is True
        assert result["capabilities"]["can_view_audit_logs"] is True
        assert result["capabilities"]["is_read_only"] is False


if __name__ == "__main__":
    pytest.main([__file__])
