"""
Test validation script to verify all test fixtures and utilities are working correctly.

This module contains tests that validate the test infrastructure itself,
ensuring that fixtures, helpers, and utilities are functioning properly.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock

from app.models.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.models.common import ProjectStatus, Priority
from .fixtures import (
    TestDataGenerator, ProjectFixtures, AuthFixtures, 
    FirestoreFixtures, TestUtilities
)
from .test_helpers import (
    APITestHelper, ValidationHelper, MockHelper, 
    TestScenarioBuilder, PerformanceTestHelper
)


class TestFixtureValidation:
    """Test the test fixtures themselves."""
    
    def test_test_data_generator(self, test_data_generator):
        """Test that TestDataGenerator produces valid data."""
        # Test random string generation
        random_str = test_data_generator.random_string(10, "test_")
        assert isinstance(random_str, str)
        assert random_str.startswith("test_")
        assert len(random_str) == 15  # 5 prefix + 10 random
        
        # Test UUID generation
        uuid_str = test_data_generator.random_uuid()
        assert isinstance(uuid_str, str)
        assert len(uuid_str) == 36  # Standard UUID length
        assert uuid_str.count('-') == 4  # Standard UUID format
        
        # Test email generation
        email = test_data_generator.random_email()
        assert isinstance(email, str)
        assert "@" in email
        assert email.endswith("example.com")
        
        # Test datetime generation
        dt = test_data_generator.random_datetime(30, 0)
        assert isinstance(dt, datetime)
        assert dt <= datetime.utcnow()
    
    def test_project_fixtures(self, project_fixtures):
        """Test that ProjectFixtures create valid project data."""
        # Test ProjectCreate fixture
        project_create = project_fixtures.create_project_data()
        assert isinstance(project_create, ProjectCreate)
        assert isinstance(project_create.name, str)
        assert isinstance(project_create.description, str)
        assert isinstance(project_create.status, ProjectStatus)
        assert isinstance(project_create.priority, Priority)
        
        # Test ProjectUpdate fixture
        project_update = project_fixtures.update_project_data(name="Updated Name")
        assert isinstance(project_update, ProjectUpdate)
        assert project_update.name == "Updated Name"
        
        # Test ProjectResponse fixture
        project_response = project_fixtures.project_response_data()
        assert isinstance(project_response, ProjectResponse)
        assert isinstance(project_response.id, str)
        assert isinstance(project_response.created_at, datetime)
        
        # Test multiple projects generation
        projects = project_fixtures.multiple_projects(count=3)
        assert len(projects) == 3
        assert all(isinstance(p, ProjectResponse) for p in projects)
    
    def test_auth_fixtures(self, auth_fixtures):
        """Test that AuthFixtures create valid auth data."""
        # Test user context
        user_context = auth_fixtures.user_context()
        assert isinstance(user_context, dict)
        assert "uid" in user_context
        assert "email" in user_context
        assert "tenant_id" in user_context
        assert "role" in user_context
        
        # Test tenant context
        tenant_context = auth_fixtures.tenant_context()
        assert isinstance(tenant_context, dict)
        assert "tenant_id" in tenant_context
        assert "user_role" in tenant_context
        assert "is_super_admin" in tenant_context
        
        # Test role contexts
        role_contexts = auth_fixtures.role_contexts()
        assert isinstance(role_contexts, dict)
        assert "viewer" in role_contexts
        assert "project_manager" in role_contexts
        assert "tenant_admin" in role_contexts
    
    def test_firestore_fixtures(self, firestore_fixtures):
        """Test that FirestoreFixtures create valid mock objects."""
        # Test mock document
        mock_doc = firestore_fixtures.mock_document(
            "test-doc-id", 
            {"name": "Test Document"}
        )
        assert mock_doc.id == "test-doc-id"
        assert mock_doc.exists is True
        assert mock_doc.to_dict() == {"name": "Test Document"}
        
        # Test mock document reference
        mock_doc_ref = firestore_fixtures.mock_document_reference("test-ref-id")
        assert mock_doc_ref.id == "test-ref-id"
        assert hasattr(mock_doc_ref, 'set')
        assert hasattr(mock_doc_ref, 'update')
        assert hasattr(mock_doc_ref, 'get')
        
        # Test mock collection
        mock_collection = firestore_fixtures.mock_collection("test-collection")
        assert hasattr(mock_collection, 'document')
        assert hasattr(mock_collection, 'where')
        assert hasattr(mock_collection, 'stream')
        
        # Test mock Firestore client
        mock_client = firestore_fixtures.mock_firestore_client()
        assert hasattr(mock_client, 'collection')
    
    def test_test_utilities(self, test_utilities, project_fixtures):
        """Test that TestUtilities provide valid validation functions."""
        # Create a valid project response
        project = project_fixtures.project_response_data()
        
        # Test project response validation (should not raise)
        test_utilities.assert_project_response_valid(project)
        
        # Test with expected fields
        test_utilities.assert_project_response_valid(
            project, 
            expected_fields={"name": project.name}
        )
        
        # Test mock service methods creation
        mock_methods = test_utilities.create_mock_service_methods()
        assert "create_project" in mock_methods
        assert "get_project" in mock_methods
        assert "list_projects" in mock_methods
        assert "update_project" in mock_methods
        assert "archive_project" in mock_methods


class TestHelperValidation:
    """Test the test helper classes."""
    
    def test_validation_helper(self, validation_helper):
        """Test that ValidationHelper provides valid validation functions."""
        # Test HTTP error assertion
        error_response = {
            'status_code': 404,
            'data': {'detail': 'Project not found'}
        }
        
        # Should not raise
        validation_helper.assert_http_error(error_response, 404, "not found")
        
        # Test project response structure validation
        project_data = {
            'id': 'test-id',
            'name': 'Test Project',
            'description': 'Test Description',
            'status': 'active',
            'priority': 'medium',
            'user_story_count': 0,
            'test_case_count': 0,
            'created_by': 'user-id',
            'created_at': '2023-01-01T00:00:00Z'
        }
        
        # Should not raise
        validation_helper.assert_project_response_structure(project_data)
    
    def test_mock_helper(self, mock_helper):
        """Test that MockHelper creates valid mocks."""
        # Test service mock chain creation
        service_methods = {
            'create_project': Mock(return_value="created"),
            'get_project': Mock(return_value="retrieved")
        }
        
        mocks = mock_helper.create_service_mock_chain(service_methods)
        assert 'create_project' in mocks
        assert 'get_project' in mocks
        assert mocks['create_project'].return_value == "created"
        
        # Test Firestore mock chain creation
        documents = [{'id': 'doc1', 'name': 'Document 1'}]
        mock_db = mock_helper.create_firestore_mock_chain(
            'test-collection', 
            documents
        )
        
        assert hasattr(mock_db, 'collection')
        collection = mock_db.collection('test-collection')
        assert hasattr(collection, 'stream')
    
    def test_scenario_builder(self, scenario_builder):
        """Test that TestScenarioBuilder creates valid scenarios."""
        # Build a simple scenario
        scenarios = (scenario_builder
                    .add_tenant_scenario(
                        'test_scenario',
                        'tenant-001',
                        [{'role': 'project_manager', 'uid': 'user-001'}],
                        [{'name': 'Test Project'}]
                    )
                    .build())
        
        assert 'test_scenario' in scenarios
        scenario = scenarios['test_scenario']
        assert 'tenant_id' in scenario
        assert 'users' in scenario
        assert 'projects' in scenario
        assert scenario['tenant_id'] == 'tenant-001'
    
    def test_performance_helper(self, performance_helper):
        """Test that PerformanceTestHelper provides valid utilities."""
        # Test response time measurement
        def dummy_function():
            return "result"
        
        result = performance_helper.measure_response_time(dummy_function)
        assert 'result' in result
        assert 'execution_time' in result
        assert 'execution_time_ms' in result
        assert result['result'] == "result"
        assert isinstance(result['execution_time'], float)
        assert isinstance(result['execution_time_ms'], float)
        
        # Test load test data creation
        def data_generator(prefix="test"):
            return f"{prefix}_data"
        
        load_data = performance_helper.create_load_test_data(
            3, data_generator, prefix="load"
        )
        assert len(load_data) == 3
        assert all(item == "load_data" for item in load_data)


class TestFixtureIntegration:
    """Test that fixtures work together correctly."""
    
    def test_fixtures_integration(
        self, 
        project_fixtures, 
        auth_fixtures, 
        test_utilities
    ):
        """Test that different fixtures work together."""
        # Create auth context
        user_context = auth_fixtures.user_context(role="project_manager")
        tenant_context = auth_fixtures.tenant_context(user_role="project_manager")
        
        # Create project data
        project = project_fixtures.project_response_data()
        
        # Validate project using utilities
        test_utilities.assert_project_response_valid(project)
        
        # Verify auth context structure
        assert user_context['role'] == "project_manager"
        assert tenant_context['user_role'] == "project_manager"
    
    def test_mock_integration(
        self, 
        firestore_fixtures, 
        project_fixtures,
        mock_helper
    ):
        """Test that mocks integrate properly with fixtures."""
        # Create project data
        projects = project_fixtures.multiple_projects(count=2)
        project_dicts = [
            {
                'id': p.id,
                'name': p.name,
                'description': p.description,
                'status': p.status.value,
                'priority': p.priority.value,
                'created_by': p.created_by,
                'created_at': p.created_at,
                'updated_at': p.updated_at,
                'user_story_count': p.user_story_count,
                'test_case_count': p.test_case_count
            }
            for p in projects
        ]
        
        # Create Firestore mocks
        mock_docs = [
            firestore_fixtures.mock_document(doc['id'], doc)
            for doc in project_dicts
        ]
        
        mock_collection = firestore_fixtures.mock_collection(
            'projects',
            documents=mock_docs
        )
        
        # Verify mock integration
        assert len(list(mock_collection.stream())) == 2
        for doc in mock_collection.stream():
            assert hasattr(doc, 'id')
            assert hasattr(doc, 'to_dict')


class TestStandardScenarios:
    """Test that standard scenarios are properly configured."""
    
    def test_standard_scenarios_structure(self, standard_scenarios):
        """Test that standard scenarios have correct structure."""
        assert isinstance(standard_scenarios, dict)
        assert 'single_tenant' in standard_scenarios
        assert 'multi_tenant' in standard_scenarios
        
        # Test single tenant scenario
        single_tenant = standard_scenarios['single_tenant']
        assert 'tenant_id' in single_tenant
        assert 'users' in single_tenant
        assert 'projects' in single_tenant
        
        # Test multi tenant scenario
        multi_tenant = standard_scenarios['multi_tenant']
        assert 'tenants' in multi_tenant
        assert len(multi_tenant['tenants']) == 2
    
    def test_role_contexts_completeness(self, role_contexts):
        """Test that all required roles are present in role contexts."""
        required_roles = [
            'viewer', 'qa_engineer', 'project_manager', 
            'tenant_admin', 'super_admin'
        ]
        
        for role in required_roles:
            assert role in role_contexts
            assert 'user' in role_contexts[role]
            assert 'tenant' in role_contexts[role]
            
            user_context = role_contexts[role]['user']
            tenant_context = role_contexts[role]['tenant']
            
            assert user_context['role'] == role
            assert tenant_context['user_role'] == role


@pytest.mark.unit
class TestFixturePerformance:
    """Test fixture performance and efficiency."""
    
    def test_fixture_creation_performance(
        self, 
        performance_helper, 
        project_fixtures
    ):
        """Test that fixtures are created efficiently."""
        # Test single project creation time
        result = performance_helper.measure_response_time(
            project_fixtures.project_response_data
        )
        
        # Should be very fast (under 10ms)
        performance_helper.assert_response_time(
            result['execution_time'], 
            10.0, 
            "Single project fixture creation"
        )
        
        # Test multiple projects creation time
        result = performance_helper.measure_response_time(
            project_fixtures.multiple_projects,
            count=100
        )
        
        # Should still be reasonable (under 100ms for 100 projects)
        performance_helper.assert_response_time(
            result['execution_time'], 
            100.0, 
            "Multiple projects fixture creation"
        )
    
    def test_mock_creation_performance(
        self, 
        performance_helper, 
        firestore_fixtures
    ):
        """Test that mocks are created efficiently."""
        # Test mock client creation time
        result = performance_helper.measure_response_time(
            firestore_fixtures.mock_firestore_client
        )
        
        # Should be very fast (under 5ms)
        performance_helper.assert_response_time(
            result['execution_time'], 
            5.0, 
            "Mock Firestore client creation"
        )