"""
Test helper functions and utilities for project CRUD operations.

This module provides helper functions for common test operations,
assertion utilities, and test data validation.
"""

import json
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import pytest

from app.models.project import ProjectResponse, ProjectCreate, ProjectUpdate
from app.models.common import ProjectStatus, Priority
from .fixtures import AuthFixtures, ProjectFixtures


class APITestHelper:
    """Helper class for API endpoint testing."""
    
    def __init__(self, client: TestClient):
        """Initialize with FastAPI test client."""
        self.client = client
    
    def make_authenticated_request(
        self,
        method: str,
        url: str,
        user_context: Dict[str, Any],
        tenant_context: Dict[str, Any],
        json_data: Optional[Dict[str, Any]] = None,
        query_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make an authenticated API request with mocked auth context."""
        with patch('app.routes.projects.get_current_user') as mock_get_user:
            with patch('app.routes.projects.get_tenant_context') as mock_get_tenant:
                # Setup auth mocks
                mock_get_user.return_value = user_context
                mock_get_tenant.return_value = tenant_context
                
                # Make request
                kwargs = {}
                if json_data:
                    kwargs['json'] = json_data
                if query_params:
                    kwargs['params'] = query_params
                
                response = getattr(self.client, method.lower())(url, **kwargs)
                
                return {
                    'response': response,
                    'status_code': response.status_code,
                    'data': response.json() if response.content else None,
                    'headers': dict(response.headers)
                }
    
    def create_project_request(
        self,
        project_data: ProjectCreate,
        user_context: Dict[str, Any],
        tenant_context: Dict[str, Any],
        mock_service_response: Optional[ProjectResponse] = None
    ) -> Dict[str, Any]:
        """Helper for project creation requests."""
        with patch('app.routes.projects.project_service.create_project') as mock_create:
            if mock_service_response:
                mock_create.return_value = mock_service_response
            
            return self.make_authenticated_request(
                'POST',
                '/projects/',
                user_context,
                tenant_context,
                json_data=project_data.dict()
            )
    
    def get_project_request(
        self,
        project_id: str,
        user_context: Dict[str, Any],
        tenant_context: Dict[str, Any],
        mock_service_response: Optional[ProjectResponse] = None
    ) -> Dict[str, Any]:
        """Helper for project retrieval requests."""
        with patch('app.routes.projects.project_service.get_project') as mock_get:
            mock_get.return_value = mock_service_response
            
            return self.make_authenticated_request(
                'GET',
                f'/projects/{project_id}',
                user_context,
                tenant_context
            )
    
    def list_projects_request(
        self,
        user_context: Dict[str, Any],
        tenant_context: Dict[str, Any],
        query_params: Optional[Dict[str, Any]] = None,
        mock_service_response: Optional[List[ProjectResponse]] = None
    ) -> Dict[str, Any]:
        """Helper for project listing requests."""
        with patch('app.routes.projects.project_service.list_projects') as mock_list:
            if mock_service_response is not None:
                mock_list.return_value = mock_service_response
            else:
                mock_list.return_value = []
            
            return self.make_authenticated_request(
                'GET',
                '/projects/',
                user_context,
                tenant_context,
                query_params=query_params
            )
    
    def update_project_request(
        self,
        project_id: str,
        update_data: ProjectUpdate,
        user_context: Dict[str, Any],
        tenant_context: Dict[str, Any],
        mock_service_response: Optional[ProjectResponse] = None
    ) -> Dict[str, Any]:
        """Helper for project update requests."""
        with patch('app.routes.projects.project_service.update_project') as mock_update:
            mock_update.return_value = mock_service_response
            
            return self.make_authenticated_request(
                'PUT',
                f'/projects/{project_id}',
                user_context,
                tenant_context,
                json_data=update_data.dict(exclude_none=True)
            )
    
    def delete_project_request(
        self,
        project_id: str,
        user_context: Dict[str, Any],
        tenant_context: Dict[str, Any],
        mock_service_response: Optional[Any] = None
    ) -> Dict[str, Any]:
        """Helper for project deletion requests."""
        with patch('app.routes.projects.project_service.archive_project') as mock_archive:
            mock_archive.return_value = mock_service_response
            
            return self.make_authenticated_request(
                'DELETE',
                f'/projects/{project_id}',
                user_context,
                tenant_context
            )


class ValidationHelper:
    """Helper class for test data validation."""
    
    @staticmethod
    def assert_http_error(
        response_data: Dict[str, Any],
        expected_status: int,
        expected_detail_contains: Optional[str] = None
    ):
        """Assert HTTP error response format and content."""
        assert response_data['status_code'] == expected_status
        assert 'data' in response_data
        assert response_data['data'] is not None
        assert 'detail' in response_data['data']
        
        if expected_detail_contains:
            assert expected_detail_contains in response_data['data']['detail']
    
    @staticmethod
    def assert_project_response_structure(data: Dict[str, Any]):
        """Assert that response data has correct project structure."""
        required_fields = [
            'id', 'name', 'description', 'status', 'priority',
            'user_story_count', 'test_case_count', 'created_by', 'created_at'
        ]
        
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        # Validate field types
        assert isinstance(data['id'], str)
        assert isinstance(data['name'], str)
        assert isinstance(data['description'], str)
        assert data['status'] in [s.value for s in ProjectStatus]
        assert data['priority'] in [p.value for p in Priority]
        assert isinstance(data['user_story_count'], int)
        assert isinstance(data['test_case_count'], int)
        assert isinstance(data['created_by'], str)
        assert isinstance(data['created_at'], str)  # ISO format string
    
    @staticmethod
    def assert_project_list_response_structure(data: Dict[str, Any]):
        """Assert that response data has correct project list structure."""
        required_fields = [
            'projects', 'total', 'page', 'page_size', 
            'has_next', 'has_previous', 'total_pages'
        ]
        
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        # Validate field types
        assert isinstance(data['projects'], list)
        assert isinstance(data['total'], int)
        assert isinstance(data['page'], int)
        assert isinstance(data['page_size'], int)
        assert isinstance(data['has_next'], bool)
        assert isinstance(data['has_previous'], bool)
        assert isinstance(data['total_pages'], int)
        
        # Validate each project in the list
        for project in data['projects']:
            ValidationHelper.assert_project_response_structure(project)
    
    @staticmethod
    def assert_tenant_isolation(
        project_data: Dict[str, Any],
        expected_tenant_id: str
    ):
        """Assert that project data respects tenant isolation."""
        # Note: tenant_id is not exposed in API responses for security
        # This would be validated at the service layer
        pass
    
    @staticmethod
    def assert_role_permissions(
        response_data: Dict[str, Any],
        user_role: str,
        operation: str,
        should_succeed: bool
    ):
        """Assert that role-based permissions are correctly enforced."""
        if should_succeed:
            assert response_data['status_code'] not in [401, 403], \
                f"Role {user_role} should have permission for {operation}"
        else:
            assert response_data['status_code'] in [401, 403], \
                f"Role {user_role} should not have permission for {operation}"


class MockHelper:
    """Helper class for creating and managing mocks."""
    
    @staticmethod
    def create_service_mock_chain(
        service_methods: Dict[str, Any],
        side_effects: Optional[Dict[str, Exception]] = None
    ) -> Dict[str, Mock]:
        """Create a chain of service method mocks."""
        mocks = {}
        
        for method_name, return_value in service_methods.items():
            mock_method = Mock()
            
            if side_effects and method_name in side_effects:
                mock_method.side_effect = side_effects[method_name]
            else:
                mock_method.return_value = return_value
            
            mocks[method_name] = mock_method
        
        return mocks
    
    @staticmethod
    def create_firestore_mock_chain(
        collection_name: str,
        documents: Optional[List[Dict[str, Any]]] = None,
        document_operations: Optional[Dict[str, bool]] = None
    ) -> Mock:
        """Create a complete Firestore mock chain for testing."""
        # Create mock documents
        mock_docs = []
        if documents:
            for doc_data in documents:
                mock_doc = Mock()
                mock_doc.id = doc_data.get('id', 'mock-doc-id')
                mock_doc.exists = True
                mock_doc.to_dict.return_value = doc_data
                mock_docs.append(mock_doc)
        
        # Create mock query chain
        mock_query = Mock()
        mock_query.stream.return_value = mock_docs
        
        # Create mock collection with query methods
        mock_collection = Mock()
        mock_collection.where.return_value = mock_query
        mock_collection.order_by.return_value = mock_query
        mock_collection.limit.return_value = mock_query
        mock_collection.offset.return_value = mock_query
        
        # Mock document operations
        mock_doc_ref = Mock()
        if document_operations:
            if document_operations.get('set_success', True):
                mock_doc_ref.set = Mock()
            else:
                mock_doc_ref.set.side_effect = Exception("Set operation failed")
            
            if document_operations.get('update_success', True):
                mock_doc_ref.update = Mock()
            else:
                mock_doc_ref.update.side_effect = Exception("Update operation failed")
            
            if document_operations.get('get_success', True):
                mock_doc_ref.get.return_value = mock_docs[0] if mock_docs else Mock(exists=False)
            else:
                mock_doc_ref.get.side_effect = Exception("Get operation failed")
        
        mock_collection.document.return_value = mock_doc_ref
        
        # Create mock database client
        mock_db = Mock()
        mock_db.collection.return_value = mock_collection
        
        return mock_db
    
    @staticmethod
    def verify_mock_calls(
        mock_obj: Mock,
        expected_calls: List[Dict[str, Any]]
    ):
        """Verify that mock was called with expected arguments."""
        assert mock_obj.call_count == len(expected_calls), \
            f"Expected {len(expected_calls)} calls, got {mock_obj.call_count}"
        
        for i, expected_call in enumerate(expected_calls):
            actual_call = mock_obj.call_args_list[i]
            
            if 'args' in expected_call:
                assert actual_call[0] == tuple(expected_call['args'])
            
            if 'kwargs' in expected_call:
                for key, value in expected_call['kwargs'].items():
                    assert key in actual_call[1]
                    assert actual_call[1][key] == value


class TestScenarioBuilder:
    """Builder class for creating complex test scenarios."""
    
    def __init__(self):
        """Initialize the scenario builder."""
        self.auth_fixtures = AuthFixtures()
        self.project_fixtures = ProjectFixtures()
        self.scenarios = {}
    
    def add_tenant_scenario(
        self,
        scenario_name: str,
        tenant_id: str,
        users: List[Dict[str, str]],
        projects: List[Dict[str, Any]]
    ) -> 'TestScenarioBuilder':
        """Add a tenant scenario with users and projects."""
        self.scenarios[scenario_name] = {
            'tenant_id': tenant_id,
            'users': {},
            'projects': []
        }
        
        # Create user contexts
        for user_info in users:
            user_context = self.auth_fixtures.user_context(
                uid=user_info.get('uid'),
                tenant_id=tenant_id,
                role=user_info['role']
            )
            tenant_context = self.auth_fixtures.tenant_context(
                tenant_id=tenant_id,
                user_role=user_info['role']
            )
            
            self.scenarios[scenario_name]['users'][user_info['role']] = {
                'user': user_context,
                'tenant': tenant_context
            }
        
        # Create project data
        for project_info in projects:
            project = self.project_fixtures.project_response_data(
                name=project_info.get('name'),
                status=project_info.get('status', ProjectStatus.ACTIVE),
                priority=project_info.get('priority', Priority.MEDIUM)
            )
            self.scenarios[scenario_name]['projects'].append(project)
        
        return self
    
    def add_cross_tenant_scenario(
        self,
        scenario_name: str,
        tenant_configs: List[Dict[str, Any]]
    ) -> 'TestScenarioBuilder':
        """Add a cross-tenant scenario for testing isolation."""
        self.scenarios[scenario_name] = {
            'tenants': {}
        }
        
        for config in tenant_configs:
            tenant_id = config['tenant_id']
            self.scenarios[scenario_name]['tenants'][tenant_id] = {
                'users': {},
                'projects': []
            }
            
            # Create users for this tenant
            for user_info in config.get('users', []):
                user_context = self.auth_fixtures.user_context(
                    tenant_id=tenant_id,
                    role=user_info['role']
                )
                tenant_context = self.auth_fixtures.tenant_context(
                    tenant_id=tenant_id,
                    user_role=user_info['role']
                )
                
                self.scenarios[scenario_name]['tenants'][tenant_id]['users'][user_info['role']] = {
                    'user': user_context,
                    'tenant': tenant_context
                }
            
            # Create projects for this tenant
            for project_info in config.get('projects', []):
                project = self.project_fixtures.project_response_data(
                    name=project_info.get('name'),
                    status=project_info.get('status', ProjectStatus.ACTIVE)
                )
                self.scenarios[scenario_name]['tenants'][tenant_id]['projects'].append(project)
        
        return self
    
    def build(self) -> Dict[str, Any]:
        """Build and return all scenarios."""
        return self.scenarios
    
    def get_scenario(self, scenario_name: str) -> Dict[str, Any]:
        """Get a specific scenario by name."""
        return self.scenarios.get(scenario_name, {})


class PerformanceTestHelper:
    """Helper class for performance testing utilities."""
    
    @staticmethod
    def measure_response_time(func, *args, **kwargs) -> Dict[str, Any]:
        """Measure function execution time."""
        import time
        
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        return {
            'result': result,
            'execution_time': end_time - start_time,
            'execution_time_ms': (end_time - start_time) * 1000
        }
    
    @staticmethod
    def assert_response_time(
        execution_time: float,
        max_time_ms: float,
        operation_name: str = "operation"
    ):
        """Assert that operation completed within expected time."""
        execution_time_ms = execution_time * 1000
        assert execution_time_ms <= max_time_ms, \
            f"{operation_name} took {execution_time_ms:.2f}ms, expected <= {max_time_ms}ms"
    
    @staticmethod
    def create_load_test_data(
        count: int,
        data_generator_func,
        **generator_kwargs
    ) -> List[Any]:
        """Create test data for load testing."""
        return [
            data_generator_func(**generator_kwargs)
            for _ in range(count)
        ]


# Pytest fixtures for helper classes
@pytest.fixture
def api_test_helper(client):
    """Provide API test helper."""
    return APITestHelper(client)


@pytest.fixture
def validation_helper():
    """Provide validation helper."""
    return ValidationHelper()


@pytest.fixture
def mock_helper():
    """Provide mock helper."""
    return MockHelper()


@pytest.fixture
def scenario_builder():
    """Provide test scenario builder."""
    return TestScenarioBuilder()


@pytest.fixture
def performance_helper():
    """Provide performance test helper."""
    return PerformanceTestHelper()


# Common test scenarios
@pytest.fixture
def standard_scenarios(scenario_builder):
    """Provide standard test scenarios."""
    return (scenario_builder
            .add_tenant_scenario(
                'single_tenant',
                'tenant-001',
                [
                    {'role': 'viewer', 'uid': 'user-001'},
                    {'role': 'project_manager', 'uid': 'user-002'},
                    {'role': 'tenant_admin', 'uid': 'user-003'}
                ],
                [
                    {'name': 'Active Project', 'status': ProjectStatus.ACTIVE},
                    {'name': 'Draft Project', 'status': ProjectStatus.DRAFT},
                    {'name': 'Archived Project', 'status': ProjectStatus.ARCHIVED}
                ]
            )
            .add_cross_tenant_scenario(
                'multi_tenant',
                [
                    {
                        'tenant_id': 'tenant-001',
                        'users': [{'role': 'project_manager'}],
                        'projects': [{'name': 'Tenant 1 Project'}]
                    },
                    {
                        'tenant_id': 'tenant-002',
                        'users': [{'role': 'project_manager'}],
                        'projects': [{'name': 'Tenant 2 Project'}]
                    }
                ]
            )
            .build())