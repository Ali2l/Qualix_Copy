"""
Test configuration and fixtures.
"""

import pytest
from unittest.mock import Mock, patch
import os
from fastapi.testclient import TestClient

# Import test utilities
from .fixtures import (
    TestDataGenerator, ProjectFixtures, AuthFixtures, 
    FirestoreFixtures, TestUtilities
)
from .test_helpers import (
    APITestHelper, ValidationHelper, MockHelper, 
    TestScenarioBuilder, PerformanceTestHelper
)

# Set environment variables for testing
os.environ["DEVELOPMENT_MODE"] = "true"
os.environ["FIREBASE_PROJECT_ID"] = "test-project"
os.environ["FIREBASE_AUTH_EMULATOR_HOST"] = "localhost:9099"
os.environ["FIRESTORE_EMULATOR_HOST"] = "localhost:8080"

# Mock Firebase before any imports
@pytest.fixture(autouse=True)
def mock_firebase():
    """Mock Firebase services for all tests."""
    with patch('firebase_admin.initialize_app'):
        with patch('firebase_admin.firestore.client') as mock_firestore:
            with patch('firebase_admin.auth.verify_id_token') as mock_verify_token:
                # Setup mock Firestore client
                mock_db = Mock()
                mock_firestore.return_value = mock_db
                
                # Setup mock auth verification
                mock_verify_token.return_value = {
                    "uid": "test-user-001",
                    "email": "test@example.com",
                    "tenant_id": "test-tenant-001",
                    "role": "project_manager"
                }
                
                yield {
                    "db": mock_db,
                    "verify_token": mock_verify_token
                }


# FastAPI test client
@pytest.fixture
def client():
    """Provide FastAPI test client."""
    from app.main import app
    return TestClient(app)


# Core fixture classes
@pytest.fixture
def test_data_generator():
    """Provide TestDataGenerator instance."""
    return TestDataGenerator()


@pytest.fixture
def project_fixtures():
    """Provide ProjectFixtures instance."""
    return ProjectFixtures()


@pytest.fixture
def auth_fixtures():
    """Provide AuthFixtures instance."""
    return AuthFixtures()


@pytest.fixture
def firestore_fixtures():
    """Provide FirestoreFixtures instance."""
    return FirestoreFixtures()


@pytest.fixture
def test_utilities():
    """Provide TestUtilities instance."""
    return TestUtilities()


# Test helper classes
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


# Common test data fixtures
@pytest.fixture
def sample_tenant_id():
    """Provide a consistent tenant ID for tests."""
    return "test-tenant-001"


@pytest.fixture
def sample_user_id():
    """Provide a consistent user ID for tests."""
    return "test-user-001"


@pytest.fixture
def sample_project_id():
    """Provide a consistent project ID for tests."""
    return "test-project-001"


@pytest.fixture
def role_contexts(auth_fixtures):
    """Provide user and tenant contexts for all roles."""
    return auth_fixtures.role_contexts()


@pytest.fixture
def sample_projects(project_fixtures, sample_tenant_id, sample_user_id):
    """Provide a list of sample projects for testing."""
    return project_fixtures.multiple_projects(
        count=5,
        tenant_id=sample_tenant_id,
        created_by=sample_user_id
    )


@pytest.fixture
def mock_firestore_client(firestore_fixtures):
    """Provide a mock Firestore client."""
    return firestore_fixtures.mock_firestore_client()


@pytest.fixture
def mock_service_methods(test_utilities):
    """Provide mock service methods with default returns."""
    return test_utilities.create_mock_service_methods()


# Standard test scenarios
@pytest.fixture
def standard_scenarios(scenario_builder):
    """Provide standard test scenarios."""
    from app.models.common import ProjectStatus
    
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


# Test configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as an end-to-end test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "requires_emulator: mark test as requiring Firestore emulator"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on file location."""
    for item in items:
        # Add markers based on test file names
        if "test_project_service" in item.nodeid:
            item.add_marker(pytest.mark.unit)
        elif "test_project_routes" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        elif "test_database" in item.nodeid:
            item.add_marker(pytest.mark.requires_emulator)
        
        # Add slow marker for tests that might be slow
        if any(keyword in item.nodeid for keyword in ["load", "performance", "stress"]):
            item.add_marker(pytest.mark.slow)