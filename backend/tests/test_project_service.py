"""
Unit tests for project service methods.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from fastapi import HTTPException

from app.services.project_service import ProjectService
from app.models.project import ProjectCreate, ProjectResponse, ProjectUpdate, ProjectArchiveResponse
from app.models.common import ProjectStatus, Priority


class TestProjectService:
    """Test cases for ProjectService class."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        # Mock the Firestore client to avoid Firebase initialization
        with patch('app.services.project_service.firestore.client') as mock_firestore:
            self.mock_db = Mock()
            mock_firestore.return_value = self.mock_db
            self.service = ProjectService()
        
        # Test data
        self.tenant_id = "test-tenant-123"
        self.user_id = "test-user-456"
        self.project_id = "test-project-789"
        
        self.valid_project_data = ProjectCreate(
            name="Test Project",
            description="A test project for unit testing",
            status=ProjectStatus.ACTIVE,
            priority=Priority.HIGH
        )
    
    @pytest.mark.asyncio
    async def test_create_project_success(self):
        """Test successful project creation with metadata and tenant isolation."""
        # Mock Firestore document reference
        mock_doc_ref = Mock()
        mock_doc_ref.id = self.project_id
        mock_doc_ref.set = Mock()
        
        # Mock collection and document methods
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method
        result = await self.service.create_project(
            self.valid_project_data, 
            self.tenant_id, 
            self.user_id
        )
        
        # Verify the result
        assert isinstance(result, ProjectResponse)
        assert result.id == self.project_id
        assert result.name == "Test Project"
        assert result.description == "A test project for unit testing"
        assert result.status == ProjectStatus.ACTIVE
        assert result.priority == Priority.HIGH
        assert result.created_by == self.user_id
        assert result.user_story_count == 0
        assert result.test_case_count == 0
        assert isinstance(result.created_at, datetime)
        assert isinstance(result.updated_at, datetime)
        
        # Verify Firestore interactions
        self.mock_db.collection.assert_called_once_with("projects")
        mock_collection.document.assert_called_once()
        mock_doc_ref.set.assert_called_once()
        
        # Verify the data passed to Firestore includes metadata
        call_args = mock_doc_ref.set.call_args[0][0]
        assert call_args["tenant_id"] == self.tenant_id
        assert call_args["created_by"] == self.user_id
        assert call_args["name"] == "Test Project"
        assert call_args["description"] == "A test project for unit testing"
        assert call_args["status"] == ProjectStatus.ACTIVE
        assert call_args["priority"] == Priority.HIGH
        assert "created_at" in call_args
        assert "updated_at" in call_args
        assert call_args["user_story_count"] == 0
        assert call_args["test_case_count"] == 0
    
    @pytest.mark.asyncio
    async def test_create_project_with_default_values(self):
        """Test project creation with default status and priority values."""
        # Create project data without explicit status and priority
        project_data = ProjectCreate(
            name="Default Project",
            description="Project with default values"
        )
        
        # Mock Firestore document reference
        mock_doc_ref = Mock()
        mock_doc_ref.id = self.project_id
        mock_doc_ref.set = Mock()
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method
        result = await self.service.create_project(
            project_data, 
            self.tenant_id, 
            self.user_id
        )
        
        # Verify default values are applied
        assert result.status == ProjectStatus.ACTIVE  # Default from model
        assert result.priority == Priority.MEDIUM  # Default from model
    
    @pytest.mark.asyncio
    async def test_create_project_firestore_error(self):
        """Test project creation failure due to Firestore error."""
        # Mock Firestore to raise an exception
        mock_collection = Mock()
        mock_collection.document.side_effect = Exception("Firestore connection error")
        self.mock_db.collection.return_value = mock_collection
        
        # Execute and verify exception is raised
        with pytest.raises(HTTPException) as exc_info:
            await self.service.create_project(
                self.valid_project_data, 
                self.tenant_id, 
                self.user_id
            )
        
        assert exc_info.value.status_code == 500
        assert "Failed to create project" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_create_project_document_set_error(self):
        """Test project creation failure when document.set() fails."""
        # Mock Firestore document reference that fails on set
        mock_doc_ref = Mock()
        mock_doc_ref.id = self.project_id
        mock_doc_ref.set.side_effect = Exception("Document write failed")
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute and verify exception is raised
        with pytest.raises(HTTPException) as exc_info:
            await self.service.create_project(
                self.valid_project_data, 
                self.tenant_id, 
                self.user_id
            )
        
        assert exc_info.value.status_code == 500
        assert "Failed to create project" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_create_project_tenant_isolation(self):
        """Test that tenant_id is properly set for tenant isolation."""
        different_tenant_id = "different-tenant-999"
        
        # Mock Firestore document reference
        mock_doc_ref = Mock()
        mock_doc_ref.id = self.project_id
        mock_doc_ref.set = Mock()
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute with different tenant ID
        result = await self.service.create_project(
            self.valid_project_data, 
            different_tenant_id, 
            self.user_id
        )
        
        # Verify tenant isolation - the result should have the correct tenant_id
        # Note: ProjectResponse doesn't include tenant_id in the model, but it's stored in Firestore
        call_args = mock_doc_ref.set.call_args[0][0]
        assert call_args["tenant_id"] == different_tenant_id
    
    @pytest.mark.asyncio
    async def test_create_project_auto_generated_id(self):
        """Test that project ID is auto-generated by Firestore."""
        # Mock multiple calls to verify different IDs
        mock_doc_ref1 = Mock()
        mock_doc_ref1.id = "auto-id-1"
        mock_doc_ref1.set = Mock()
        
        mock_doc_ref2 = Mock()
        mock_doc_ref2.id = "auto-id-2"
        mock_doc_ref2.set = Mock()
        
        mock_collection = Mock()
        mock_collection.document.side_effect = [mock_doc_ref1, mock_doc_ref2]
        self.mock_db.collection.return_value = mock_collection
        
        # Create first project
        result1 = await self.service.create_project(
            self.valid_project_data, 
            self.tenant_id, 
            self.user_id
        )
        
        # Create second project
        result2 = await self.service.create_project(
            self.valid_project_data, 
            self.tenant_id, 
            self.user_id
        )
        
        # Verify different auto-generated IDs
        assert result1.id == "auto-id-1"
        assert result2.id == "auto-id-2"
        assert result1.id != result2.id
        
        # Verify document() was called without parameters (auto-generation)
        assert mock_collection.document.call_count == 2
        mock_collection.document.assert_called_with()  # No parameters = auto-generate
    
    @pytest.mark.asyncio
    async def test_get_project_success(self):
        """Test successful project retrieval with tenant validation."""
        # Mock Firestore document
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.id = self.project_id
        mock_doc.to_dict.return_value = {
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.HIGH,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 5,
            "test_case_count": 10
        }
        
        # Mock Firestore document reference
        mock_doc_ref = Mock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method
        result = await self.service.get_project(self.project_id, self.tenant_id)
        
        # Verify the result
        assert isinstance(result, ProjectResponse)
        assert result.id == self.project_id
        assert result.name == "Test Project"
        assert result.description == "A test project"
        assert result.status == ProjectStatus.ACTIVE
        assert result.priority == Priority.HIGH
        assert result.created_by == self.user_id
        assert result.user_story_count == 5
        assert result.test_case_count == 10
        
        # Verify Firestore interactions
        self.mock_db.collection.assert_called_once_with("projects")
        mock_collection.document.assert_called_once_with(self.project_id)
        mock_doc_ref.get.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_project_not_found(self):
        """Test project retrieval when project doesn't exist."""
        # Mock Firestore document that doesn't exist
        mock_doc = Mock()
        mock_doc.exists = False
        
        mock_doc_ref = Mock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method
        result = await self.service.get_project(self.project_id, self.tenant_id)
        
        # Verify None is returned
        assert result is None
        
        # Verify Firestore interactions
        self.mock_db.collection.assert_called_once_with("projects")
        mock_collection.document.assert_called_once_with(self.project_id)
        mock_doc_ref.get.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_project_cross_tenant_access(self):
        """Test tenant isolation - project from different tenant should return None."""
        different_tenant_id = "different-tenant-999"
        
        # Mock Firestore document with different tenant_id
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.id = self.project_id
        mock_doc.to_dict.return_value = {
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.HIGH,
            "tenant_id": different_tenant_id,  # Different tenant
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 5,
            "test_case_count": 10
        }
        
        mock_doc_ref = Mock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method with original tenant_id
        result = await self.service.get_project(self.project_id, self.tenant_id)
        
        # Verify None is returned (tenant isolation)
        assert result is None
        
        # Verify Firestore interactions
        self.mock_db.collection.assert_called_once_with("projects")
        mock_collection.document.assert_called_once_with(self.project_id)
        mock_doc_ref.get.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_project_invalid_id(self):
        """Test project retrieval with invalid project ID."""
        # Test with empty string
        result = await self.service.get_project("", self.tenant_id)
        assert result is None
        
        # Test with None (converted to empty string)
        result = await self.service.get_project("   ", self.tenant_id)
        assert result is None
        
        # Verify no Firestore calls were made for invalid IDs
        self.mock_db.collection.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_get_project_firestore_error(self):
        """Test project retrieval failure due to Firestore error."""
        # Mock Firestore to raise an exception
        mock_doc_ref = Mock()
        mock_doc_ref.get.side_effect = Exception("Firestore connection error")
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute and verify exception is raised
        with pytest.raises(HTTPException) as exc_info:
            await self.service.get_project(self.project_id, self.tenant_id)
        
        assert exc_info.value.status_code == 500
        assert "Failed to retrieve project" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_get_project_document_conversion_error(self):
        """Test project retrieval failure when document conversion fails."""
        # Mock Firestore document with invalid data
        mock_doc = Mock()
        mock_doc.exists = True
        mock_doc.id = self.project_id
        mock_doc.to_dict.side_effect = Exception("Document conversion failed")
        
        mock_doc_ref = Mock()
        mock_doc_ref.get.return_value = mock_doc
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Execute and verify exception is raised
        with pytest.raises(HTTPException) as exc_info:
            await self.service.get_project(self.project_id, self.tenant_id)
        
        assert exc_info.value.status_code == 500
        assert "Failed to retrieve project" in str(exc_info.value.detail)
    
    def _create_mock_query_chain(self, mock_docs, has_status_filter=False, has_offset=False):
        """Helper method to create a properly mocked Firestore query chain."""
        # Create the final query that returns documents
        mock_final_query = Mock()
        mock_final_query.stream.return_value = mock_docs
        
        # Build the chain backwards based on what methods will be called
        current_query = mock_final_query
        
        # limit() is always called
        mock_limit_query = Mock()
        mock_limit_query.limit.return_value = current_query
        current_query = mock_limit_query
        
        # offset() is called if offset > 0
        if has_offset:
            mock_offset_query = Mock()
            mock_offset_query.offset.return_value = current_query
            current_query = mock_offset_query
        
        # order_by() is always called
        mock_order_query = Mock()
        mock_order_query.order_by.return_value = current_query
        current_query = mock_order_query
        
        # Second where() is called if status filter is provided
        if has_status_filter:
            mock_status_query = Mock()
            mock_status_query.where.return_value = current_query
            current_query = mock_status_query
        
        # First where() is always called (tenant filter)
        mock_tenant_query = Mock()
        mock_tenant_query.where.return_value = current_query
        
        # Collection is always called
        mock_collection = Mock()
        mock_collection.where.return_value = mock_tenant_query
        
        self.mock_db.collection.return_value = mock_collection
        
        return {
            'collection': mock_collection,
            'tenant_query': mock_tenant_query,
            'status_query': mock_status_query if has_status_filter else None,
            'order_query': mock_order_query,
            'offset_query': mock_offset_query if has_offset else None,
            'limit_query': mock_limit_query,
            'final_query': mock_final_query
        }
    
    @pytest.mark.asyncio
    async def test_list_projects_success(self):
        """Test successful project listing with tenant filtering."""
        # Mock Firestore documents
        mock_docs = []
        for i in range(3):
            mock_doc = Mock()
            mock_doc.id = f"project-{i}"
            mock_doc.to_dict.return_value = {
                "name": f"Test Project {i}",
                "description": f"Description {i}",
                "status": ProjectStatus.ACTIVE,
                "priority": Priority.MEDIUM,
                "tenant_id": self.tenant_id,
                "created_by": self.user_id,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "user_story_count": i * 2,
                "test_case_count": i * 3
            }
            mock_docs.append(mock_doc)
        
        # Set up mock query chain (no status filter, no offset)
        mocks = self._create_mock_query_chain(mock_docs, has_status_filter=False, has_offset=False)
        
        # Execute the method
        result = await self.service.list_projects(self.tenant_id)
        
        # Verify the result
        assert len(result) == 3
        for i, project in enumerate(result):
            assert isinstance(project, ProjectResponse)
            assert project.id == f"project-{i}"
            assert project.name == f"Test Project {i}"
            assert project.description == f"Description {i}"
            assert project.status == ProjectStatus.ACTIVE
            assert project.user_story_count == i * 2
            assert project.test_case_count == i * 3
        
        # Verify Firestore interactions
        self.mock_db.collection.assert_called_once_with("projects")
        mocks['collection'].where.assert_called_once_with("tenant_id", "==", self.tenant_id)
    
    @pytest.mark.asyncio
    async def test_list_projects_with_status_filter(self):
        """Test project listing with status filtering."""
        # Mock Firestore documents with different statuses
        mock_docs = []
        statuses = [ProjectStatus.ACTIVE, ProjectStatus.DRAFT, ProjectStatus.ARCHIVED]
        for i, status in enumerate(statuses):
            mock_doc = Mock()
            mock_doc.id = f"project-{i}"
            mock_doc.to_dict.return_value = {
                "name": f"Test Project {i}",
                "description": f"Description {i}",
                "status": status,
                "priority": Priority.MEDIUM,
                "tenant_id": self.tenant_id,
                "created_by": self.user_id,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "user_story_count": 0,
                "test_case_count": 0
            }
            mock_docs.append(mock_doc)
        
        # Set up mock query chain (with status filter, no offset)
        mocks = self._create_mock_query_chain(mock_docs, has_status_filter=True, has_offset=False)
        
        # Execute the method with status filter
        result = await self.service.list_projects(
            self.tenant_id, 
            status_filter="active"
        )
        
        # Verify the result
        assert len(result) == 3  # All docs returned by mock
        
        # Verify Firestore interactions - should have two where clauses
        self.mock_db.collection.assert_called_once_with("projects")
        mocks['collection'].where.assert_called_once_with("tenant_id", "==", self.tenant_id)
        mocks['tenant_query'].where.assert_called_once_with("status", "==", "active")
    
    @pytest.mark.asyncio
    async def test_list_projects_with_search_query(self):
        """Test project listing with search functionality."""
        # Mock Firestore documents with different names
        mock_docs = []
        names = ["API Testing Project", "UI Automation", "Performance Tests"]
        for i, name in enumerate(names):
            mock_doc = Mock()
            mock_doc.id = f"project-{i}"
            mock_doc.to_dict.return_value = {
                "name": name,
                "description": f"Description for {name}",
                "status": ProjectStatus.ACTIVE,
                "priority": Priority.MEDIUM,
                "tenant_id": self.tenant_id,
                "created_by": self.user_id,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "user_story_count": 0,
                "test_case_count": 0
            }
            mock_docs.append(mock_doc)
        
        # Mock Firestore query chain
        mock_query = Mock()
        mock_query.stream.return_value = mock_docs
        
        mock_limit_query = Mock()
        mock_limit_query.limit.return_value = mock_query
        
        mock_order_query = Mock()
        mock_order_query.order_by.return_value = mock_limit_query
        
        mock_where_query = Mock()
        mock_where_query.where.return_value = mock_order_query
        
        mock_collection = Mock()
        mock_collection.where.return_value = mock_where_query
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method with search query
        result = await self.service.list_projects(
            self.tenant_id, 
            search_query="testing"
        )
        
        # Verify the result - should only return projects matching "testing"
        assert len(result) == 2  # "API Testing Project" and "Performance Tests"
        project_names = [p.name for p in result]
        assert "API Testing Project" in project_names
        assert "Performance Tests" in project_names
        assert "UI Automation" not in project_names
    
    @pytest.mark.asyncio
    async def test_list_projects_with_pagination(self):
        """Test project listing with pagination parameters."""
        # Mock Firestore documents
        mock_docs = []
        for i in range(5):
            mock_doc = Mock()
            mock_doc.id = f"project-{i}"
            mock_doc.to_dict.return_value = {
                "name": f"Test Project {i}",
                "description": f"Description {i}",
                "status": ProjectStatus.ACTIVE,
                "priority": Priority.MEDIUM,
                "tenant_id": self.tenant_id,
                "created_by": self.user_id,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "user_story_count": 0,
                "test_case_count": 0
            }
            mock_docs.append(mock_doc)
        
        # Mock Firestore query chain with pagination
        mock_query = Mock()
        mock_query.stream.return_value = mock_docs
        
        mock_limit_query = Mock()
        mock_limit_query.limit.return_value = mock_query
        
        mock_offset_query = Mock()
        mock_offset_query.offset.return_value = mock_limit_query
        
        mock_order_query = Mock()
        mock_order_query.order_by.return_value = mock_offset_query
        
        mock_where_query = Mock()
        mock_where_query.where.return_value = mock_order_query
        
        mock_collection = Mock()
        mock_collection.where.return_value = mock_where_query
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method with pagination
        result = await self.service.list_projects(
            self.tenant_id, 
            limit=10,
            offset=5
        )
        
        # Verify the result
        assert len(result) == 5
        
        # Verify pagination was applied
        mock_offset_query.offset.assert_called_once_with(5)
        mock_limit_query.limit.assert_called_once_with(10)
    
    @pytest.mark.asyncio
    async def test_list_projects_empty_result(self):
        """Test project listing when no projects exist."""
        # Mock empty Firestore query result
        mock_query = Mock()
        mock_query.stream.return_value = []
        
        mock_limit_query = Mock()
        mock_limit_query.limit.return_value = mock_query
        
        mock_order_query = Mock()
        mock_order_query.order_by.return_value = mock_limit_query
        
        mock_where_query = Mock()
        mock_where_query.where.return_value = mock_order_query
        
        mock_collection = Mock()
        mock_collection.where.return_value = mock_where_query
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method
        result = await self.service.list_projects(self.tenant_id)
        
        # Verify empty result
        assert result == []
        assert len(result) == 0
    
    @pytest.mark.asyncio
    async def test_list_projects_invalid_parameters(self):
        """Test project listing with invalid parameters."""
        # Mock Firestore query chain
        mock_query = Mock()
        mock_query.stream.return_value = []
        
        mock_limit_query = Mock()
        mock_limit_query.limit.return_value = mock_query
        
        mock_order_query = Mock()
        mock_order_query.order_by.return_value = mock_limit_query
        
        mock_where_query = Mock()
        mock_where_query.where.return_value = mock_order_query
        
        mock_collection = Mock()
        mock_collection.where.return_value = mock_where_query
        self.mock_db.collection.return_value = mock_collection
        
        # Execute the method with invalid parameters
        result = await self.service.list_projects(
            self.tenant_id, 
            limit=-5,  # Invalid limit
            offset=-10,  # Invalid offset
            status_filter="invalid_status"  # Invalid status
        )
        
        # Should still work with corrected parameters
        assert result == []
        
        # Verify corrected limit was used (should be 50, the default)
        mock_limit_query.limit.assert_called_once_with(50)
    
    @pytest.mark.asyncio
    async def test_list_projects_firestore_error(self):
        """Test project listing failure due to Firestore error."""
        # Mock Firestore to raise an exception
        mock_collection = Mock()
        mock_collection.where.side_effect = Exception("Firestore connection error")
        self.mock_db.collection.return_value = mock_collection
        
        # Execute and verify exception is raised
        with pytest.raises(HTTPException) as exc_info:
            await self.service.list_projects(self.tenant_id)
        
        assert exc_info.value.status_code == 500
        assert "Failed to list projects" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_update_project_success(self):
        """Test successful project update with ownership validation."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Original Project",
            "description": "Original description",
            "status": ProjectStatus.DRAFT,
            "priority": Priority.LOW,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock updated project data
        updated_project_data = existing_project_data.copy()
        updated_project_data.update({
            "name": "Updated Project",
            "description": "Updated description",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.HIGH
        })
        
        # Mock the get_project calls (before and after update)
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.side_effect = [
                ProjectResponse(**existing_project_data),  # First call (validation)
                ProjectResponse(**updated_project_data)    # Second call (return updated)
            ]
            
            # Mock Firestore document update
            mock_doc_ref = Mock()
            mock_doc_ref.update = Mock()
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Create update data
            update_data = ProjectUpdate(
                name="Updated Project",
                description="Updated description",
                status=ProjectStatus.ACTIVE,
                priority=Priority.HIGH
            )
            
            # Execute the method
            result = await self.service.update_project(
                self.project_id,
                update_data,
                self.tenant_id,
                self.user_id
            )
            
            # Verify the result
            assert isinstance(result, ProjectResponse)
            assert result.name == "Updated Project"
            assert result.description == "Updated description"
            assert result.status == ProjectStatus.ACTIVE
            assert result.priority == Priority.HIGH
            
            # Verify get_project was called twice (validation + return)
            assert mock_get_project.call_count == 2
            mock_get_project.assert_any_call(self.project_id, self.tenant_id)
            
            # Verify Firestore update was called
            self.mock_db.collection.assert_called_once_with("projects")
            mock_collection.document.assert_called_once_with(self.project_id)
            mock_doc_ref.update.assert_called_once()
            
            # Verify update data includes metadata
            update_call_args = mock_doc_ref.update.call_args[0][0]
            assert update_call_args["name"] == "Updated Project"
            assert update_call_args["description"] == "Updated description"
            assert update_call_args["status"] == ProjectStatus.ACTIVE
            assert update_call_args["priority"] == Priority.HIGH
            assert "updated_at" in update_call_args
            assert update_call_args["updated_by"] == self.user_id
    
    @pytest.mark.asyncio
    async def test_update_project_not_found(self):
        """Test project update when project doesn't exist or belongs to different tenant."""
        # Mock get_project to return None (not found)
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = None
            
            # Create update data
            update_data = ProjectUpdate(name="Updated Project")
            
            # Execute the method
            result = await self.service.update_project(
                self.project_id,
                update_data,
                self.tenant_id,
                self.user_id
            )
            
            # Verify None is returned
            assert result is None
            
            # Verify get_project was called for validation
            mock_get_project.assert_called_once_with(self.project_id, self.tenant_id)
    
    @pytest.mark.asyncio
    async def test_update_project_partial_update(self):
        """Test partial project update with only some fields."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Original Project",
            "description": "Original description",
            "status": ProjectStatus.DRAFT,
            "priority": Priority.LOW,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock updated project data (only name changed)
        updated_project_data = existing_project_data.copy()
        updated_project_data["name"] = "Updated Name Only"
        
        # Mock the get_project calls
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.side_effect = [
                ProjectResponse(**existing_project_data),
                ProjectResponse(**updated_project_data)
            ]
            
            # Mock Firestore document update
            mock_doc_ref = Mock()
            mock_doc_ref.update = Mock()
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Create partial update data (only name)
            update_data = ProjectUpdate(name="Updated Name Only")
            
            # Execute the method
            result = await self.service.update_project(
                self.project_id,
                update_data,
                self.tenant_id,
                self.user_id
            )
            
            # Verify the result
            assert isinstance(result, ProjectResponse)
            assert result.name == "Updated Name Only"
            
            # Verify only name and metadata were updated
            update_call_args = mock_doc_ref.update.call_args[0][0]
            assert update_call_args["name"] == "Updated Name Only"
            assert "description" not in update_call_args  # Not included in partial update
            assert "status" not in update_call_args
            assert "priority" not in update_call_args
            assert "updated_at" in update_call_args
            assert update_call_args["updated_by"] == self.user_id
    
    @pytest.mark.asyncio
    async def test_update_project_no_valid_fields(self):
        """Test project update when no valid fields are provided."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Original Project",
            "description": "Original description",
            "status": ProjectStatus.DRAFT,
            "priority": Priority.LOW,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Create empty update data
            update_data = ProjectUpdate()
            
            # Execute the method
            result = await self.service.update_project(
                self.project_id,
                update_data,
                self.tenant_id,
                self.user_id
            )
            
            # Verify existing project is returned unchanged
            assert isinstance(result, ProjectResponse)
            assert result.name == "Original Project"
            
            # Verify get_project was called only once (no update performed)
            mock_get_project.assert_called_once_with(self.project_id, self.tenant_id)
    
    @pytest.mark.asyncio
    async def test_update_project_field_filtering(self):
        """Test that only allowed fields are updated."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Original Project",
            "description": "Original description",
            "status": ProjectStatus.DRAFT,
            "priority": Priority.LOW,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock the get_project calls
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.side_effect = [
                ProjectResponse(**existing_project_data),
                ProjectResponse(**existing_project_data)
            ]
            
            # Mock Firestore document update
            mock_doc_ref = Mock()
            mock_doc_ref.update = Mock()
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Create update data with only allowed fields
            update_data = ProjectUpdate(
                name="Updated Project",
                description="Updated description"
            )
            
            # Execute the method
            result = await self.service.update_project(
                self.project_id,
                update_data,
                self.tenant_id,
                self.user_id
            )
            
            # Verify update was called
            mock_doc_ref.update.assert_called_once()
            
            # Verify only allowed fields plus metadata were included
            update_call_args = mock_doc_ref.update.call_args[0][0]
            allowed_fields = {"name", "description", "status", "priority"}
            metadata_fields = {"updated_at", "updated_by"}
            
            for field in update_call_args:
                assert field in allowed_fields or field in metadata_fields
    
    @pytest.mark.asyncio
    async def test_update_project_firestore_error(self):
        """Test project update failure due to Firestore error."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Original Project",
            "description": "Original description",
            "status": ProjectStatus.DRAFT,
            "priority": Priority.LOW,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Mock Firestore to raise an exception
            mock_doc_ref = Mock()
            mock_doc_ref.update.side_effect = Exception("Firestore update failed")
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Create update data
            update_data = ProjectUpdate(name="Updated Project")
            
            # Execute and verify exception is raised
            with pytest.raises(HTTPException) as exc_info:
                await self.service.update_project(
                    self.project_id,
                    update_data,
                    self.tenant_id,
                    self.user_id
                )
            
            assert exc_info.value.status_code == 500
            assert "Failed to update project" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_archive_project_success(self):
        """Test successful project archiving with ownership validation."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Mock Firestore document update
            mock_doc_ref = Mock()
            mock_doc_ref.update = Mock()
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Execute the method
            result = await self.service.archive_project(
                self.project_id,
                self.tenant_id,
                self.user_id
            )
            
            # Verify the result
            assert isinstance(result, ProjectArchiveResponse)
            assert result.id == self.project_id
            assert result.name == "Test Project"
            assert result.archived_by == self.user_id
            assert isinstance(result.archived_at, datetime)
            assert result.message == "Project has been successfully archived"
            
            # Verify get_project was called for validation
            mock_get_project.assert_called_once_with(self.project_id, self.tenant_id)
            
            # Verify Firestore update was called
            self.mock_db.collection.assert_called_once_with("projects")
            mock_collection.document.assert_called_once_with(self.project_id)
            mock_doc_ref.update.assert_called_once()
            
            # Verify archive data includes proper fields
            update_call_args = mock_doc_ref.update.call_args[0][0]
            assert update_call_args["status"] == ProjectStatus.ARCHIVED
            assert "archived_at" in update_call_args
            assert update_call_args["archived_by"] == self.user_id
            assert "updated_at" in update_call_args
            assert update_call_args["updated_by"] == self.user_id
    
    @pytest.mark.asyncio
    async def test_archive_project_not_found(self):
        """Test project archiving when project doesn't exist or belongs to different tenant."""
        # Mock get_project to return None (not found)
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = None
            
            # Execute the method
            result = await self.service.archive_project(
                self.project_id,
                self.tenant_id,
                self.user_id
            )
            
            # Verify None is returned
            assert result is None
            
            # Verify get_project was called for validation
            mock_get_project.assert_called_once_with(self.project_id, self.tenant_id)
    
    @pytest.mark.asyncio
    async def test_archive_project_already_archived(self):
        """Test archiving a project that is already archived."""
        archived_time = datetime.utcnow()
        
        # Mock existing archived project
        existing_project_data = {
            "id": self.project_id,
            "name": "Already Archived Project",
            "description": "A project that's already archived",
            "status": ProjectStatus.ARCHIVED,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "archived_at": archived_time,
            "archived_by": "previous-user-123",
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return archived project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Execute the method
            result = await self.service.archive_project(
                self.project_id,
                self.tenant_id,
                self.user_id
            )
            
            # Verify the result indicates already archived
            assert isinstance(result, ProjectArchiveResponse)
            assert result.id == self.project_id
            assert result.name == "Already Archived Project"
            assert result.archived_at == archived_time  # Original archive time
            assert result.archived_by == "previous-user-123"  # Original archiver
            assert result.message == "Project was already archived"
            
            # Verify get_project was called for validation
            mock_get_project.assert_called_once_with(self.project_id, self.tenant_id)
    
    @pytest.mark.asyncio
    async def test_archive_project_tenant_isolation(self):
        """Test that archiving enforces tenant isolation."""
        different_tenant_id = "different-tenant-999"
        
        # Mock get_project to return None (cross-tenant access)
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = None
            
            # Execute the method with different tenant
            result = await self.service.archive_project(
                self.project_id,
                different_tenant_id,
                self.user_id
            )
            
            # Verify None is returned (access denied)
            assert result is None
            
            # Verify get_project was called with the different tenant
            mock_get_project.assert_called_once_with(self.project_id, different_tenant_id)
    
    @pytest.mark.asyncio
    async def test_archive_project_firestore_error(self):
        """Test project archiving failure due to Firestore error."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Mock Firestore to raise an exception
            mock_doc_ref = Mock()
            mock_doc_ref.update.side_effect = Exception("Firestore update failed")
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Execute and verify exception is raised
            with pytest.raises(HTTPException) as exc_info:
                await self.service.archive_project(
                    self.project_id,
                    self.tenant_id,
                    self.user_id
                )
            
            assert exc_info.value.status_code == 500
            assert "Failed to archive project" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_archive_project_status_change(self):
        """Test that archiving properly changes project status."""
        # Mock existing active project
        existing_project_data = {
            "id": self.project_id,
            "name": "Active Project",
            "description": "An active project to be archived",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.HIGH,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 5,
            "test_case_count": 10
        }
        
        # Mock get_project to return active project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Mock Firestore document update
            mock_doc_ref = Mock()
            mock_doc_ref.update = Mock()
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Execute the method
            result = await self.service.archive_project(
                self.project_id,
                self.tenant_id,
                self.user_id
            )
            
            # Verify the result
            assert isinstance(result, ProjectArchiveResponse)
            assert result.id == self.project_id
            assert result.name == "Active Project"
            
            # Verify Firestore update was called with correct status
            update_call_args = mock_doc_ref.update.call_args[0][0]
            assert update_call_args["status"] == ProjectStatus.ARCHIVED
            
            # Verify all required archive fields are present
            required_fields = {"status", "archived_at", "archived_by", "updated_at", "updated_by"}
            for field in required_fields:
                assert field in update_call_args

    @pytest.mark.asyncio
    async def test_get_project_stats_success(self):
        """Test successful project statistics retrieval."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 5,
            "test_case_count": 10
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Mock user stories query
            mock_user_stories_doc = Mock()
            mock_user_stories_query = Mock()
            mock_user_stories_query.stream.return_value = [mock_user_stories_doc] * 5
            
            mock_user_stories_where2 = Mock()
            mock_user_stories_where2.where.return_value = mock_user_stories_query
            
            mock_user_stories_where1 = Mock()
            mock_user_stories_where1.where.return_value = mock_user_stories_where2
            
            mock_user_stories_collection = Mock()
            mock_user_stories_collection.where.return_value = mock_user_stories_where1
            
            # Mock test cases query
            mock_test_cases_doc = Mock()
            mock_test_cases_query = Mock()
            mock_test_cases_query.stream.return_value = [mock_test_cases_doc] * 10
            
            mock_test_cases_where2 = Mock()
            mock_test_cases_where2.where.return_value = mock_test_cases_query
            
            mock_test_cases_where1 = Mock()
            mock_test_cases_where1.where.return_value = mock_test_cases_where2
            
            mock_test_cases_collection = Mock()
            mock_test_cases_collection.where.return_value = mock_test_cases_where1
            
            # Mock db.collection to return appropriate collections
            def mock_collection(name):
                if name == "user-stories":
                    return mock_user_stories_collection
                elif name == "test-cases":
                    return mock_test_cases_collection
                else:
                    return Mock()
            
            self.mock_db.collection.side_effect = mock_collection
            
            # Execute the method
            result = await self.service.get_project_stats(self.project_id, self.tenant_id)
            
            # Verify the result
            assert result["project_id"] == self.project_id
            assert result["user_stories_count"] == 5
            assert result["test_cases_count"] == 10
            assert result["status"] == ProjectStatus.ACTIVE
            assert "created_at" in result
            assert "updated_at" in result
            
            # Verify get_project was called
            mock_get_project.assert_called_once_with(self.project_id, self.tenant_id)

    @pytest.mark.asyncio
    async def test_get_project_stats_project_not_found(self):
        """Test project statistics when project doesn't exist."""
        # Mock get_project to return None
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = None
            
            # Execute and verify exception is raised
            with pytest.raises(HTTPException) as exc_info:
                await self.service.get_project_stats(self.project_id, self.tenant_id)
            
            assert exc_info.value.status_code == 404
            assert "Project not found" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_validate_project_access_success(self):
        """Test successful project access validation."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Test with valid roles
            valid_roles = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
            for role in valid_roles:
                result = await self.service.validate_project_access(
                    self.project_id, 
                    self.tenant_id, 
                    role
                )
                assert result is True

    @pytest.mark.asyncio
    async def test_validate_project_access_invalid_role(self):
        """Test project access validation with invalid role."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Test Project",
            "description": "A test project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock get_project to return existing project
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = ProjectResponse(**existing_project_data)
            
            # Test with invalid role
            result = await self.service.validate_project_access(
                self.project_id, 
                self.tenant_id, 
                "invalid_role"
            )
            assert result is False

    @pytest.mark.asyncio
    async def test_validate_project_access_project_not_found(self):
        """Test project access validation when project doesn't exist."""
        # Mock get_project to return None
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.return_value = None
            
            # Test access validation
            result = await self.service.validate_project_access(
                self.project_id, 
                self.tenant_id, 
                "project_manager"
            )
            assert result is False

    @pytest.mark.asyncio
    async def test_create_project_with_logging_context(self):
        """Test that project creation properly sets and clears logging context."""
        # Mock Firestore document reference
        mock_doc_ref = Mock()
        mock_doc_ref.id = self.project_id
        mock_doc_ref.set = Mock()
        
        mock_collection = Mock()
        mock_collection.document.return_value = mock_doc_ref
        self.mock_db.collection.return_value = mock_collection
        
        # Mock logging context managers
        with patch('app.services.project_service.audit_logger') as mock_audit_logger:
            with patch('app.services.project_service.performance_logger') as mock_perf_logger:
                # Execute the method
                result = await self.service.create_project(
                    self.valid_project_data, 
                    self.tenant_id, 
                    self.user_id
                )
                
                # Verify logging context was set and cleared
                mock_audit_logger.set_request_context.assert_called_once_with(
                    tenant_id=self.tenant_id, 
                    user_id=self.user_id
                )
                mock_audit_logger.clear_request_context.assert_called_once()
                
                mock_perf_logger.set_request_context.assert_called_once_with(
                    tenant_id=self.tenant_id, 
                    user_id=self.user_id
                )
                mock_perf_logger.clear_request_context.assert_called_once()

    @pytest.mark.asyncio
    async def test_list_projects_with_conversion_errors(self):
        """Test project listing handles document conversion errors gracefully."""
        # Mock Firestore documents - one valid, one invalid
        mock_valid_doc = Mock()
        mock_valid_doc.id = "valid-project"
        mock_valid_doc.to_dict.return_value = {
            "name": "Valid Project",
            "description": "A valid project",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.MEDIUM,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        mock_invalid_doc = Mock()
        mock_invalid_doc.id = "invalid-project"
        mock_invalid_doc.to_dict.return_value = {
            "name": None,  # Invalid - will cause ProjectResponse validation to fail
            "description": "Invalid project",
            "status": "invalid_status",  # Invalid enum value
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": "invalid_date",  # Invalid date format
            "updated_at": datetime.utcnow(),
            "user_story_count": "not_a_number",  # Invalid type
            "test_case_count": 0
        }
        
        mock_docs = [mock_valid_doc, mock_invalid_doc]
        
        # Set up mock query chain
        mocks = self._create_mock_query_chain(mock_docs, has_status_filter=False, has_offset=False)
        
        # Execute the method
        result = await self.service.list_projects(self.tenant_id)
        
        # Verify only valid project is returned
        assert len(result) == 1
        assert result[0].id == "valid-project"
        assert result[0].name == "Valid Project"

    @pytest.mark.asyncio
    async def test_update_project_no_changes_needed(self):
        """Test project update when provided values are same as existing."""
        # Mock existing project
        existing_project_data = {
            "id": self.project_id,
            "name": "Unchanged Project",
            "description": "Unchanged description",
            "status": ProjectStatus.ACTIVE,
            "priority": Priority.HIGH,
            "tenant_id": self.tenant_id,
            "created_by": self.user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "user_story_count": 0,
            "test_case_count": 0
        }
        
        # Mock the get_project calls
        with patch.object(self.service, 'get_project') as mock_get_project:
            mock_get_project.side_effect = [
                ProjectResponse(**existing_project_data),
                ProjectResponse(**existing_project_data)
            ]
            
            # Mock Firestore document update
            mock_doc_ref = Mock()
            mock_doc_ref.update = Mock()
            
            mock_collection = Mock()
            mock_collection.document.return_value = mock_doc_ref
            self.mock_db.collection.return_value = mock_collection
            
            # Create update data with same values as existing
            update_data = ProjectUpdate(
                name="Unchanged Project",  # Same as existing
                description="Unchanged description",  # Same as existing
                status=ProjectStatus.ACTIVE,  # Same as existing
                priority=Priority.HIGH  # Same as existing
            )
            
            # Execute the method
            result = await self.service.update_project(
                self.project_id,
                update_data,
                self.tenant_id,
                self.user_id
            )
            
            # Verify the result
            assert isinstance(result, ProjectResponse)
            
            # Verify update was still called (metadata fields will be different)
            mock_doc_ref.update.assert_called_once()
            
            # Verify metadata fields were updated even if content didn't change
            update_call_args = mock_doc_ref.update.call_args[0][0]
            assert "updated_at" in update_call_args
            assert update_call_args["updated_by"] == self.user_id