"""
Integration tests for project routes.

This module contains comprehensive tests for all project CRUD endpoints,
including authentication, authorization, tenant isolation, and error handling.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
import json

from app.main import app
from app.models.project import ProjectResponse, ProjectCreate, ProjectUpdate, ProjectArchiveResponse
from app.models.common import ProjectStatus, Priority


# Test client
client = TestClient(app)


class TestProjectRoutes:
    """Test class for project route endpoints."""
    
    @pytest.fixture
    def mock_user_context(self):
        """Mock user context for authenticated requests."""
        return {
            "uid": "test-user-001",
            "email": "test@example.com",
            "email_verified": True,
            "tenant_id": "test-tenant-001",
            "role": "project_manager",
            "custom_claims": {},
            "token": "mock-jwt-token"
        }
    
    @pytest.fixture
    def mock_tenant_context(self):
        """Mock tenant context for requests."""
        return {
            "tenant_id": "test-tenant-001",
            "user_role": "project_manager",
            "is_super_admin": False,
            "can_access_all_tenants": False
        }
    
    @pytest.fixture
    def sample_project(self):
        """Sample project data for tests."""
        return ProjectResponse(
            id="test-project-001",
            name="Test Project",
            description="Test project description",
            status=ProjectStatus.ACTIVE,
            priority=Priority.MEDIUM,
            user_story_count=5,
            test_case_count=10,
            created_by="test-user-001",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
    
    @pytest.fixture
    def sample_project_create(self):
        """Sample project creation data."""
        return ProjectCreate(
            name="New Test Project",
            description="New test project description",
            status=ProjectStatus.ACTIVE,
            priority=Priority.HIGH
        )
    
    @pytest.fixture
    def sample_project_update(self):
        """Sample project update data."""
        return ProjectUpdate(
            name="Updated Test Project",
            description="Updated test project description",
            status=ProjectStatus.DRAFT
        )


class TestListProjects(TestProjectRoutes):
    """Tests for GET /projects endpoint."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_list_projects_success(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project
    ):
        """Test successful project listing."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.return_value = [sample_project]
        
        # Make request
        response = client.get("/projects/")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert "total" in data
        assert "page" in data
        assert len(data["projects"]) == 1
        assert data["projects"][0]["id"] == "test-project-001"
        
        # Verify service was called with correct parameters
        mock_list_projects.assert_called()
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_list_projects_with_filters(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project
    ):
        """Test project listing with filters and pagination."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.return_value = [sample_project]
        
        # Make request with query parameters
        response = client.get("/projects/?page=2&limit=5&status=active&search=test")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 2
        assert data["page_size"] == 5
        
        # Verify service was called with filters
        mock_list_projects.assert_called()
    
    @patch('app.routes.projects.get_current_user')
    def test_list_projects_unauthorized(self, mock_get_current_user):
        """Test project listing without authentication."""
        # Setup mock to raise exception
        from fastapi import HTTPException
        mock_get_current_user.side_effect = HTTPException(status_code=401, detail="User not authenticated")
        
        # Make request
        response = client.get("/projects/")
        
        # Assertions
        assert response.status_code == 401


class TestCreateProject(TestProjectRoutes):
    """Tests for POST /projects endpoint."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.create_project')
    def test_create_project_success(
        self, 
        mock_create_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project_create,
        sample_project
    ):
        """Test successful project creation."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_create_project.return_value = sample_project
        
        # Make request
        response = client.post(
            "/projects/",
            json=sample_project_create.dict()
        )
        
        # Assertions
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == "test-project-001"
        assert data["name"] == "Test Project"
        
        # Verify service was called with correct parameters
        mock_create_project.assert_called_once()
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    def test_create_project_insufficient_permissions(
        self, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context,
        sample_project_create
    ):
        """Test project creation with insufficient permissions."""
        # Setup mocks with viewer role
        user_context = {
            "uid": "test-user-001",
            "role": "viewer",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Make request
        response = client.post(
            "/projects/",
            json=sample_project_create.dict()
        )
        
        # Assertions
        assert response.status_code == 403
        data = response.json()
        assert "Insufficient permissions" in data["detail"]
    
    def test_create_project_invalid_data(self):
        """Test project creation with invalid data."""
        # Make request with invalid data (missing required fields)
        response = client.post(
            "/projects/",
            json={"name": ""}  # Empty name should fail validation
        )
        
        # Assertions
        assert response.status_code == 422


class TestGetProject(TestProjectRoutes):
    """Tests for GET /projects/{id} endpoint."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.get_project')
    def test_get_project_success(
        self, 
        mock_get_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project
    ):
        """Test successful project retrieval."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_get_project.return_value = sample_project
        
        # Make request
        response = client.get("/projects/test-project-001")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "test-project-001"
        assert data["name"] == "Test Project"
        
        # Verify service was called with correct parameters
        mock_get_project.assert_called_once_with(
            project_id="test-project-001",
            tenant_id="test-tenant-001"
        )
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.get_project')
    def test_get_project_not_found(
        self, 
        mock_get_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context
    ):
        """Test project retrieval when project doesn't exist."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_get_project.return_value = None  # Project not found
        
        # Make request
        response = client.get("/projects/nonexistent-project")
        
        # Assertions
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Project not found"
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    def test_get_project_invalid_id(
        self, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context
    ):
        """Test project retrieval with invalid project ID."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Make request with empty project ID
        response = client.get("/projects/   ")  # Whitespace only
        
        # Assertions
        assert response.status_code == 404


class TestUpdateProject(TestProjectRoutes):
    """Tests for PUT /projects/{id} endpoint."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.update_project')
    def test_update_project_success(
        self, 
        mock_update_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project_update,
        sample_project
    ):
        """Test successful project update."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_update_project.return_value = sample_project
        
        # Make request
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "test-project-001"
        
        # Verify service was called with correct parameters
        mock_update_project.assert_called_once()
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    def test_update_project_insufficient_permissions(
        self, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context,
        sample_project_update
    ):
        """Test project update with insufficient permissions."""
        # Setup mocks with qa_engineer role (insufficient for updates)
        user_context = {
            "uid": "test-user-001",
            "role": "qa_engineer",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Make request
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        
        # Assertions
        assert response.status_code == 403
        data = response.json()
        assert "Insufficient permissions" in data["detail"]
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.update_project')
    def test_update_project_not_found(
        self, 
        mock_update_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project_update
    ):
        """Test project update when project doesn't exist."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_update_project.return_value = None  # Project not found
        
        # Make request
        response = client.put(
            "/projects/nonexistent-project",
            json=sample_project_update.dict()
        )
        
        # Assertions
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Project not found"


class TestDeleteProject(TestProjectRoutes):
    """Tests for DELETE /projects/{id} endpoint."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.archive_project')
    def test_delete_project_success(
        self, 
        mock_archive_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context
    ):
        """Test successful project archiving."""
        # Setup mocks with tenant_admin role
        user_context = {
            "uid": "test-user-001",
            "role": "tenant_admin",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        archive_response = ProjectArchiveResponse(
            id="test-project-001",
            name="Test Project",
            archived_at=datetime.utcnow(),
            archived_by="test-user-001",
            message="Project has been successfully archived"
        )
        mock_archive_project.return_value = archive_response
        
        # Make request
        response = client.delete("/projects/test-project-001")
        
        # Assertions
        assert response.status_code == 204
        
        # Verify service was called with correct parameters
        mock_archive_project.assert_called_once_with(
            project_id="test-project-001",
            tenant_id="test-tenant-001",
            user_id="test-user-001"
        )
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    def test_delete_project_insufficient_permissions(
        self, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context
    ):
        """Test project deletion with insufficient permissions."""
        # Setup mocks with project_manager role (insufficient for deletion)
        user_context = {
            "uid": "test-user-001",
            "role": "project_manager",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Make request
        response = client.delete("/projects/test-project-001")
        
        # Assertions
        assert response.status_code == 403
        data = response.json()
        assert "Insufficient permissions" in data["detail"]
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.archive_project')
    def test_delete_project_not_found(
        self, 
        mock_archive_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context
    ):
        """Test project deletion when project doesn't exist."""
        # Setup mocks with tenant_admin role
        user_context = {
            "uid": "test-user-001",
            "role": "tenant_admin",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_archive_project.return_value = None  # Project not found
        
        # Make request
        response = client.delete("/projects/nonexistent-project")
        
        # Assertions
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Project not found"


class TestTenantIsolation(TestProjectRoutes):
    """Tests for tenant isolation across all endpoints."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.get_project')
    def test_cross_tenant_access_blocked(
        self, 
        mock_get_project, 
        mock_get_tenant_context, 
        mock_get_current_user
    ):
        """Test that cross-tenant access is properly blocked."""
        # Setup mocks - user from tenant-001 trying to access tenant-002 project
        user_context = {
            "uid": "test-user-001",
            "role": "project_manager",
            "tenant_id": "test-tenant-001"
        }
        tenant_context = {
            "tenant_id": "test-tenant-001",
            "user_role": "project_manager",
            "is_super_admin": False,
            "can_access_all_tenants": False
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = tenant_context
        mock_get_project.return_value = None  # Service returns None for cross-tenant access
        
        # Make request
        response = client.get("/projects/cross-tenant-project")
        
        # Assertions
        assert response.status_code == 404  # Should return 404, not 403, to prevent info disclosure
        data = response.json()
        assert data["detail"] == "Project not found"


class TestErrorHandling(TestProjectRoutes):
    """Tests for error handling scenarios."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_service_error_handling(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context
    ):
        """Test handling of service layer errors."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.side_effect = Exception("Database connection failed")
        
        # Make request
        response = client.get("/projects/")
        
        # Assertions
        assert response.status_code == 500
        data = response.json()
        assert "Failed to retrieve projects" in data["detail"]

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.create_project')
    def test_create_project_service_error(
        self, 
        mock_create_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project_create
    ):
        """Test project creation with service layer error."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_create_project.side_effect = Exception("Firestore connection failed")
        
        # Make request
        response = client.post(
            "/projects/",
            json=sample_project_create.dict()
        )
        
        # Assertions
        assert response.status_code == 500
        data = response.json()
        assert "Failed to create project" in data["detail"]

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.update_project')
    def test_update_project_service_error(
        self, 
        mock_update_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project_update
    ):
        """Test project update with service layer error."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_update_project.side_effect = Exception("Database update failed")
        
        # Make request
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        
        # Assertions
        assert response.status_code == 500
        data = response.json()
        assert "Failed to update project" in data["detail"]

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.archive_project')
    def test_delete_project_service_error(
        self, 
        mock_archive_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context
    ):
        """Test project deletion with service layer error."""
        # Setup mocks with tenant_admin role
        user_context = {
            "uid": "test-user-001",
            "role": "tenant_admin",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_archive_project.side_effect = Exception("Archive operation failed")
        
        # Make request
        response = client.delete("/projects/test-project-001")
        
        # Assertions
        assert response.status_code == 500
        data = response.json()
        assert "Failed to archive project" in data["detail"]


class TestValidationScenarios(TestProjectRoutes):
    """Tests for various validation scenarios."""
    
    def test_create_project_name_validation(self):
        """Test project creation with invalid name values."""
        # Test empty name
        response = client.post(
            "/projects/",
            json={
                "name": "",
                "description": "Valid description",
                "status": "active",
                "priority": "medium"
            }
        )
        assert response.status_code == 422
        
        # Test whitespace-only name
        response = client.post(
            "/projects/",
            json={
                "name": "   ",
                "description": "Valid description",
                "status": "active",
                "priority": "medium"
            }
        )
        assert response.status_code == 422
        
        # Test name too long (over 255 characters)
        long_name = "a" * 256
        response = client.post(
            "/projects/",
            json={
                "name": long_name,
                "description": "Valid description",
                "status": "active",
                "priority": "medium"
            }
        )
        assert response.status_code == 422

    def test_create_project_description_validation(self):
        """Test project creation with invalid description values."""
        # Test missing description (required for creation)
        response = client.post(
            "/projects/",
            json={
                "name": "Valid Name",
                "status": "active",
                "priority": "medium"
            }
        )
        assert response.status_code == 422
        
        # Test empty description
        response = client.post(
            "/projects/",
            json={
                "name": "Valid Name",
                "description": "",
                "status": "active",
                "priority": "medium"
            }
        )
        assert response.status_code == 422
        
        # Test description too long (over 2000 characters)
        long_description = "a" * 2001
        response = client.post(
            "/projects/",
            json={
                "name": "Valid Name",
                "description": long_description,
                "status": "active",
                "priority": "medium"
            }
        )
        assert response.status_code == 422

    def test_create_project_enum_validation(self):
        """Test project creation with invalid enum values."""
        # Test invalid status
        response = client.post(
            "/projects/",
            json={
                "name": "Valid Name",
                "description": "Valid description",
                "status": "invalid_status",
                "priority": "medium"
            }
        )
        assert response.status_code == 422
        
        # Test invalid priority
        response = client.post(
            "/projects/",
            json={
                "name": "Valid Name",
                "description": "Valid description",
                "status": "active",
                "priority": "invalid_priority"
            }
        )
        assert response.status_code == 422

    def test_update_project_partial_validation(self):
        """Test project update with partial data validation."""
        # Test update with only name (should be valid)
        response = client.put(
            "/projects/test-project-001",
            json={"name": "Updated Name Only"}
        )
        # Note: This will fail auth, but validation should pass
        assert response.status_code != 422
        
        # Test update with invalid name
        response = client.put(
            "/projects/test-project-001",
            json={"name": ""}
        )
        assert response.status_code == 422
        
        # Test update with invalid enum
        response = client.put(
            "/projects/test-project-001",
            json={"status": "invalid_status"}
        )
        assert response.status_code == 422


class TestPaginationAndFiltering(TestProjectRoutes):
    """Tests for pagination and filtering functionality."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_list_projects_pagination_parameters(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project
    ):
        """Test project listing with various pagination parameters."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.return_value = [sample_project]
        
        # Test with valid pagination
        response = client.get("/projects/?page=1&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 10
        
        # Test with invalid page (should default to 1)
        response = client.get("/projects/?page=0&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        
        # Test with invalid limit (should default to 50)
        response = client.get("/projects/?page=1&limit=0")
        assert response.status_code == 200
        data = response.json()
        assert data["page_size"] == 50
        
        # Test with limit too high (should cap at 100)
        response = client.get("/projects/?page=1&limit=200")
        assert response.status_code == 200
        data = response.json()
        assert data["page_size"] == 100

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_list_projects_filtering_parameters(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project
    ):
        """Test project listing with various filtering parameters."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.return_value = [sample_project]
        
        # Test with status filter
        response = client.get("/projects/?status=active")
        assert response.status_code == 200
        
        # Test with search query
        response = client.get("/projects/?search=test%20project")
        assert response.status_code == 200
        
        # Test with combined filters
        response = client.get("/projects/?status=active&search=test&page=1&limit=20")
        assert response.status_code == 200
        
        # Verify service was called with correct parameters
        mock_list_projects.assert_called()

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_list_projects_empty_results(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context
    ):
        """Test project listing with no results."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.return_value = []  # Empty results
        
        # Make request
        response = client.get("/projects/")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["projects"] == []
        assert data["total"] == 0
        assert data["has_next"] is False
        assert data["has_previous"] is False


class TestRoleBasedAccess(TestProjectRoutes):
    """Tests for role-based access control."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.list_projects')
    def test_viewer_role_read_access(
        self, 
        mock_list_projects, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context,
        sample_project
    ):
        """Test that viewer role can read projects."""
        # Setup mocks with viewer role
        user_context = {
            "uid": "test-user-001",
            "role": "viewer",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_list_projects.return_value = [sample_project]
        
        # Test list projects (should work)
        response = client.get("/projects/")
        assert response.status_code == 200
        
        # Test get project (should work)
        with patch('app.routes.projects.project_service.get_project') as mock_get_project:
            mock_get_project.return_value = sample_project
            response = client.get("/projects/test-project-001")
            assert response.status_code == 200

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    def test_qa_engineer_role_limited_access(
        self, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context,
        sample_project_create,
        sample_project_update
    ):
        """Test that qa_engineer role has limited write access."""
        # Setup mocks with qa_engineer role
        user_context = {
            "uid": "test-user-001",
            "role": "qa_engineer",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Test create project (should fail)
        response = client.post(
            "/projects/",
            json=sample_project_create.dict()
        )
        assert response.status_code == 403
        
        # Test update project (should fail)
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        assert response.status_code == 403
        
        # Test delete project (should fail)
        response = client.delete("/projects/test-project-001")
        assert response.status_code == 403

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.create_project')
    @patch('app.routes.projects.project_service.update_project')
    def test_project_manager_role_full_access(
        self, 
        mock_update_project,
        mock_create_project,
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context,
        sample_project_create,
        sample_project_update,
        sample_project
    ):
        """Test that project_manager role has full access except delete."""
        # Setup mocks with project_manager role
        user_context = {
            "uid": "test-user-001",
            "role": "project_manager",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_create_project.return_value = sample_project
        mock_update_project.return_value = sample_project
        
        # Test create project (should work)
        response = client.post(
            "/projects/",
            json=sample_project_create.dict()
        )
        assert response.status_code == 201
        
        # Test update project (should work)
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        assert response.status_code == 200
        
        # Test delete project (should fail - only tenant_admin can delete)
        response = client.delete("/projects/test-project-001")
        assert response.status_code == 403

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.create_project')
    @patch('app.routes.projects.project_service.update_project')
    @patch('app.routes.projects.project_service.archive_project')
    def test_tenant_admin_role_full_access(
        self, 
        mock_archive_project,
        mock_update_project,
        mock_create_project,
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_tenant_context,
        sample_project_create,
        sample_project_update,
        sample_project
    ):
        """Test that tenant_admin role has full access including delete."""
        # Setup mocks with tenant_admin role
        user_context = {
            "uid": "test-user-001",
            "role": "tenant_admin",
            "tenant_id": "test-tenant-001"
        }
        mock_get_current_user.return_value = user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        mock_create_project.return_value = sample_project
        mock_update_project.return_value = sample_project
        
        archive_response = ProjectArchiveResponse(
            id="test-project-001",
            name="Test Project",
            archived_at=datetime.utcnow(),
            archived_by="test-user-001",
            message="Project has been successfully archived"
        )
        mock_archive_project.return_value = archive_response
        
        # Test create project (should work)
        response = client.post(
            "/projects/",
            json=sample_project_create.dict()
        )
        assert response.status_code == 201
        
        # Test update project (should work)
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        assert response.status_code == 200
        
        # Test delete project (should work)
        response = client.delete("/projects/test-project-001")
        assert response.status_code == 204


class TestConcurrencyAndEdgeCases(TestProjectRoutes):
    """Tests for concurrency and edge case scenarios."""
    
    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    @patch('app.routes.projects.project_service.update_project')
    def test_concurrent_update_handling(
        self, 
        mock_update_project, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context,
        sample_project_update
    ):
        """Test handling of concurrent update scenarios."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Simulate concurrent update conflict
        from fastapi import HTTPException
        mock_update_project.side_effect = HTTPException(
            status_code=409, 
            detail="Project was modified by another user"
        )
        
        # Make request
        response = client.put(
            "/projects/test-project-001",
            json=sample_project_update.dict()
        )
        
        # Assertions
        assert response.status_code == 409
        data = response.json()
        assert "modified by another user" in data["detail"]

    def test_malformed_json_handling(self):
        """Test handling of malformed JSON in requests."""
        # Test with invalid JSON
        response = client.post(
            "/projects/",
            data="invalid json content",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_missing_content_type(self):
        """Test handling of requests without proper content type."""
        response = client.post(
            "/projects/",
            data='{"name": "Test", "description": "Test"}',
            headers={"Content-Type": "text/plain"}
        )
        # Should still work as FastAPI is flexible with content types
        assert response.status_code in [422, 401]  # Either validation or auth error

    @patch('app.routes.projects.get_current_user')
    @patch('app.routes.projects.get_tenant_context')
    def test_special_characters_in_project_data(
        self, 
        mock_get_tenant_context, 
        mock_get_current_user,
        mock_user_context,
        mock_tenant_context
    ):
        """Test handling of special characters in project data."""
        # Setup mocks
        mock_get_current_user.return_value = mock_user_context
        mock_get_tenant_context.return_value = mock_tenant_context
        
        # Test with special characters
        project_data = {
            "name": "Test Project with Special Chars: !@#$%^&*()",
            "description": "Description with unicode: 测试项目 🚀 émojis",
            "status": "active",
            "priority": "medium"
        }
        
        with patch('app.routes.projects.project_service.create_project') as mock_create:
            mock_create.return_value = Mock(id="test-id", **project_data)
            
            response = client.post("/projects/", json=project_data)
            # Should handle special characters properly
            assert response.status_code == 201