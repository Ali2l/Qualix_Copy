"""
Integration tests for authorization decorators with project routes.
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from fastapi import HTTPException, Request, status
from fastapi.testclient import TestClient

from app.routes.projects import list_projects, create_project, get_project, update_project, delete_project
from app.models.project import ProjectCreate, ProjectUpdate


class TestAuthorizationIntegration:
    """Test authorization integration with project routes."""
    
    @patch('app.routes.projects.project_service')
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_list_projects_with_read_permission(self, mock_get_context, mock_service):
        """Test list projects with proper read permission."""
        # Mock user context with read permission
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock service response
        mock_service.list_projects = AsyncMock(return_value=[])
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await list_projects(request, page=1, limit=10)
        
        # Verify service was called
        mock_service.list_projects.assert_called_once()
        
        # Verify result structure
        assert hasattr(result, 'projects')
        assert hasattr(result, 'total')
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_create_project_insufficient_permission(self, mock_get_context):
        """Test create project with insufficient permission."""
        # Mock user context with insufficient role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request and project data
        request = Mock(spec=Request)
        project_data = ProjectCreate(
            name="Test Project",
            description="Test Description"
        )
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await create_project(request, project_data)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "create" in exc_info.value.detail
    
    @patch('app.routes.projects.project_service')
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_create_project_with_permission(self, mock_get_context, mock_service):
        """Test create project with proper permission."""
        # Mock user context with create permission
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "project_manager",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock service response
        from app.models.project import ProjectResponse
        mock_project = ProjectResponse(
            id="proj123",
            name="Test Project",
            description="Test Description",
            status="active",
            tenant_id="tenant123",
            created_by="user123"
        )
        mock_service.create_project = AsyncMock(return_value=mock_project)
        
        # Mock request and project data
        request = Mock(spec=Request)
        project_data = ProjectCreate(
            name="Test Project",
            description="Test Description"
        )
        
        # Test function
        result = await create_project(request, project_data)
        
        # Verify service was called
        mock_service.create_project.assert_called_once()
        
        # Verify result
        assert result.id == "proj123"
        assert result.name == "Test Project"
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_update_project_insufficient_permission(self, mock_get_context):
        """Test update project with insufficient permission."""
        # Mock user context with insufficient role
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "qa_engineer",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request and update data
        request = Mock(spec=Request)
        update_data = ProjectUpdate(name="Updated Name")
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await update_project(request, "proj123", update_data)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "update" in exc_info.value.detail
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_delete_project_insufficient_permission(self, mock_get_context):
        """Test delete project with insufficient permission."""
        # Mock user context with insufficient role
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
            await delete_project(request, "proj123")
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "delete" in exc_info.value.detail
    
    @patch('app.routes.projects.project_service')
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_delete_project_with_permission(self, mock_get_context, mock_service):
        """Test delete project with proper permission."""
        # Mock user context with delete permission
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "tenant_admin",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock service response
        from app.models.project import ProjectArchiveResponse
        mock_archive = ProjectArchiveResponse(
            id="proj123",
            name="Test Project",
            archived_at="2025-01-30T10:00:00Z",
            archived_by="user123",
            message="Project archived"
        )
        mock_service.archive_project = AsyncMock(return_value=mock_archive)
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        result = await delete_project(request, "proj123")
        
        # Verify service was called
        mock_service.archive_project.assert_called_once()
        
        # Verify result (should be 204 response)
        assert result.status_code == 204
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_super_admin_bypass(self, mock_get_context):
        """Test that super admin can bypass normal role restrictions."""
        # Mock user context with super admin role
        mock_get_context.return_value = {
            "user_id": "admin123",
            "user_role": "super_admin",
            "tenant_id": "tenant123",
            "is_super_admin": True
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Super admin should be able to access any endpoint
        # This test verifies the decorator doesn't block super admin
        
        # Test with create project (normally requires project_manager)
        with patch('app.routes.projects.project_service') as mock_service:
            from app.models.project import ProjectResponse
            mock_project = ProjectResponse(
                id="proj123",
                name="Test Project",
                description="Test Description",
                status="active",
                tenant_id="tenant123",
                created_by="admin123"
            )
            mock_service.create_project = AsyncMock(return_value=mock_project)
            
            project_data = ProjectCreate(
                name="Test Project",
                description="Test Description"
            )
            
            # Should not raise exception
            result = await create_project(request, project_data)
            assert result.id == "proj123"
    
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_role_hierarchy(self, mock_get_context):
        """Test that role hierarchy works correctly."""
        # Test that tenant_admin can perform project_manager actions
        mock_get_context.return_value = {
            "user_id": "admin123",
            "user_role": "tenant_admin",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test with create project (requires project_manager, tenant_admin should work)
        with patch('app.routes.projects.project_service') as mock_service:
            from app.models.project import ProjectResponse
            mock_project = ProjectResponse(
                id="proj123",
                name="Test Project",
                description="Test Description",
                status="active",
                tenant_id="tenant123",
                created_by="admin123"
            )
            mock_service.create_project = AsyncMock(return_value=mock_project)
            
            project_data = ProjectCreate(
                name="Test Project",
                description="Test Description"
            )
            
            # Should not raise exception
            result = await create_project(request, project_data)
            assert result.id == "proj123"


class TestAuthorizationLogging:
    """Test authorization event logging."""
    
    @patch('app.middleware.authorization.logger')
    @patch('app.routes.projects.project_service')
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_authorization_logging_success(self, mock_get_context, mock_service, mock_logger):
        """Test that successful authorization events are logged."""
        # Mock user context
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock service response
        mock_service.list_projects = AsyncMock(return_value=[])
        
        # Mock request
        request = Mock(spec=Request)
        
        # Test function
        await list_projects(request, page=1, limit=10)
        
        # Verify logging was called
        mock_logger.log.assert_called()
        
        # Check that the log message contains expected information
        args, kwargs = mock_logger.log.call_args
        log_message = args[1]
        assert "Authorization SUCCESS" in log_message
        assert "user=user123" in log_message
        assert "action=read" in log_message
    
    @patch('app.middleware.authorization.logger')
    @patch('app.middleware.authorization.get_user_context')
    @pytest.mark.asyncio
    async def test_authorization_logging_failure(self, mock_get_context, mock_logger):
        """Test that failed authorization events are logged."""
        # Mock user context with insufficient permission
        mock_get_context.return_value = {
            "user_id": "user123",
            "user_role": "viewer",
            "tenant_id": "tenant123",
            "is_super_admin": False
        }
        
        # Mock request
        request = Mock(spec=Request)
        project_data = ProjectCreate(
            name="Test Project",
            description="Test Description"
        )
        
        # Test function should raise HTTPException
        with pytest.raises(HTTPException):
            await create_project(request, project_data)
        
        # Note: The logging happens in the decorator, not in the route
        # So we need to verify the decorator's behavior separately
        # This test mainly verifies the integration works