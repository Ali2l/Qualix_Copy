"""
Integration tests for RBAC-protected API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
from app.main import app

client = TestClient(app)


class TestTestCasesAPIRBAC:
    """Test RBAC protection on test cases API endpoints."""
    
    def setup_method(self):
        """Setup for each test method."""
        self.base_url = "/api/v1/test-cases"
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_test_cases_viewer_allowed(self, mock_get_tenant, mock_get_user):
        """Test viewer can read test cases."""
        mock_get_user.return_value = {
            "user_id": "viewer_user",
            "user_role": "viewer",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        with patch('app.services.mongodb_test_case_service.MongoDBTestCaseService.get_test_cases') as mock_service:
            mock_service.return_value = []
            
            response = client.get(self.base_url)
            
            # Should be allowed for viewer
            assert response.status_code == 200
            assert "testCases" in response.json()["data"]
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_test_cases_no_permission_denied(self, mock_get_tenant, mock_get_user):
        """Test user without TESTCASE_READ permission is denied."""
        mock_get_user.return_value = {
            "user_id": "no_perm_user",
            "user_role": "invalid_role",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        response = client.get(self.base_url)
        
        # Should be denied for invalid role
        assert response.status_code == 403
        assert "Insufficient permissions" in response.json()["detail"]
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_test_cases_cross_tenant_denied(self, mock_get_tenant, mock_get_user):
        """Test cross-tenant access is denied."""
        mock_get_user.return_value = {
            "user_id": "viewer_user",
            "user_role": "viewer",
            "tenant_id": "tenant_a"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "tenant_b"  # Different tenant
        }
        
        response = client.get(self.base_url)
        
        # Should be denied for cross-tenant access
        assert response.status_code == 404
        assert "Resource not found" in response.json()["detail"]
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_test_cases_super_admin_cross_tenant_allowed(self, mock_get_tenant, mock_get_user):
        """Test super admin can access cross-tenant resources."""
        mock_get_user.return_value = {
            "user_id": "super_user",
            "user_role": "super_admin",
            "tenant_id": "tenant_a"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "tenant_b"  # Different tenant
        }
        
        with patch('app.services.mongodb_test_case_service.MongoDBTestCaseService.get_test_cases') as mock_service:
            mock_service.return_value = []
            
            response = client.get(self.base_url)
            
            # Should be allowed for super admin
            assert response.status_code == 200


class TestUsersAPIRBAC:
    """Test RBAC protection on users API endpoints."""
    
    def setup_method(self):
        """Setup for each test method."""
        self.base_url = "/api/v1/users"
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_users_tenant_admin_allowed(self, mock_get_tenant, mock_get_user):
        """Test tenant admin can read users."""
        mock_get_user.return_value = {
            "user_id": "admin_user",
            "user_role": "tenant_admin",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        with patch('app.services.mongodb_user_service.MongoDBUserService.list_all_users') as mock_service:
            mock_service.return_value = []
            
            response = client.get(self.base_url)
            
            # Should be allowed for tenant admin
            assert response.status_code == 200
            assert "data" in response.json()
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_users_qa_engineer_denied(self, mock_get_tenant, mock_get_user):
        """Test qa_engineer cannot read users."""
        mock_get_user.return_value = {
            "user_id": "qa_user",
            "user_role": "qa_engineer",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        response = client.get(self.base_url)
        
        # Should be denied for qa_engineer
        assert response.status_code == 403
        assert "Insufficient permissions" in response.json()["detail"]
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_pending_users_tenant_admin_allowed(self, mock_get_tenant, mock_get_user):
        """Test tenant admin can read pending users."""
        mock_get_user.return_value = {
            "user_id": "admin_user",
            "user_role": "tenant_admin",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        with patch('app.services.mongodb_user_service.MongoDBUserService.list_pending_users') as mock_service:
            mock_service.return_value = []
            
            response = client.get(f"{self.base_url}/pending")
            
            # Should be allowed for tenant admin
            assert response.status_code == 200
            assert "data" in response.json()
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_pending_users_viewer_denied(self, mock_get_tenant, mock_get_user):
        """Test viewer cannot read pending users."""
        mock_get_user.return_value = {
            "user_id": "viewer_user",
            "user_role": "viewer",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        response = client.get(f"{self.base_url}/pending")
        
        # Should be denied for viewer
        assert response.status_code == 403
        assert "Insufficient permissions" in response.json()["detail"]


class TestSettingsAPIRBAC:
    """Test RBAC protection on settings API endpoints."""
    
    def setup_method(self):
        """Setup for each test method."""
        self.base_url = "/api/settings"
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_settings_tenant_admin_allowed(self, mock_get_tenant, mock_get_user):
        """Test tenant admin can read settings."""
        mock_get_user.return_value = {
            "user_id": "admin_user",
            "user_role": "tenant_admin",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        with patch('app.db.tenant_router.get_tenant_db_from_request') as mock_db:
            mock_db.return_value = Mock()
            
            with patch('app.services.mongodb_settings_service.MongoDBSettingsService.get_settings') as mock_service:
                mock_service.return_value = {}
                
                response = client.get(self.base_url)
                
                # Should be allowed for tenant admin
                assert response.status_code == 200
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.get_tenant_context')
    def test_get_settings_project_manager_denied(self, mock_get_tenant, mock_get_user):
        """Test project manager cannot read settings."""
        mock_get_user.return_value = {
            "user_id": "pm_user",
            "user_role": "project_manager",
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        response = client.get(self.base_url)
        
        # Should be denied for project manager
        assert response.status_code == 403
        assert "Insufficient permissions" in response.json()["detail"]


class TestRolePermissionMatrix:
    """Test role permission matrix against actual API endpoints."""
    
    @pytest.mark.parametrize("role,endpoint,expected_status", [
        # Test case permissions
        ("viewer", "GET /api/v1/test-cases", 200),
        ("qa_engineer", "GET /api/v1/test-cases", 200),
        ("project_manager", "GET /api/v1/test-cases", 200),
        ("tenant_admin", "GET /api/v1/test-cases", 200),
        ("super_admin", "GET /api/v1/test-cases", 200),
        
        # User management permissions
        ("viewer", "GET /api/v1/users", 403),
        ("qa_engineer", "GET /api/v1/users", 403),
        ("project_manager", "GET /api/v1/users", 403),
        ("tenant_admin", "GET /api/v1/users", 200),
        ("super_admin", "GET /api/v1/users", 200),
        
        # Settings permissions
        ("viewer", "GET /api/settings", 403),
        ("qa_engineer", "GET /api/settings", 403),
        ("project_manager", "GET /api/settings", 403),
        ("tenant_admin", "GET /api/settings", 200),
        ("super_admin", "GET /api/settings", 200),
    ])
    @patch('app.middleware.authorization.get_tenant_context')
    @patch('app.middleware.authorization.get_user_context')
    def test_role_endpoint_permissions(self, mock_get_user, mock_get_tenant, role, endpoint, expected_status):
        """Test role permissions against actual endpoints."""
        mock_get_user.return_value = {
            "user_id": f"{role}_user",
            "user_role": role,
            "tenant_id": "test_tenant"
        }
        mock_get_tenant.return_value = {
            "tenant_id": "test_tenant"
        }
        
        # Mock all services that might be called
        with patch('app.services.mongodb_test_case_service.MongoDBTestCaseService.get_test_cases') as mock_tc_service, \
             patch('app.services.mongodb_user_service.MongoDBUserService.list_all_users') as mock_user_service, \
             patch('app.db.tenant_router.get_tenant_db_from_request') as mock_db, \
             patch('app.services.mongodb_settings_service.MongoDBSettingsService.get_settings') as mock_settings_service:
            
            mock_tc_service.return_value = []
            mock_user_service.return_value = []
            mock_db.return_value = Mock()
            mock_settings_service.return_value = {}
            
            method, url = endpoint.split(" ", 1)
            
            if method == "GET":
                response = client.get(url)
            elif method == "POST":
                response = client.post(url, json={})
            elif method == "PUT":
                response = client.put(url, json={})
            elif method == "DELETE":
                response = client.delete(url)
            else:
                pytest.skip(f"Unsupported method: {method}")
            
            assert response.status_code == expected_status, \
                f"Role {role} accessing {endpoint} should return {expected_status}, got {response.status_code}"


class TestRBACErrorHandling:
    """Test RBAC error handling and logging."""
    
    @patch('app.middleware.authorization.get_user_context')
    def test_missing_user_context(self, mock_get_user):
        """Test behavior when user context is missing."""
        mock_get_user.side_effect = Exception("User context not found")
        
        response = client.get("/api/v1/test-cases")
        
        # Should return 500 for internal server error
        assert response.status_code == 500
        assert "Authorization check failed" in response.json()["detail"]
    
    @patch('app.middleware.authorization.get_user_context')
    @patch('app.middleware.authorization.log_authorization_event')
    def test_authorization_logging(self, mock_log_event, mock_get_user):
        """Test that authorization events are logged."""
        mock_get_user.return_value = {
            "user_id": "test_user",
            "user_role": "viewer",
            "tenant_id": "test_tenant"
        }
        
        response = client.get("/api/v1/users")  # Should fail for viewer
        
        # Should log the denied access
        mock_log_event.assert_called()
        call_args = mock_log_event.call_args[1]
        assert call_args["success"] is False
        assert call_args["user_role"] == "viewer"
        assert "Insufficient permissions" in call_args["reason"]


if __name__ == "__main__":
    pytest.main([__file__])
