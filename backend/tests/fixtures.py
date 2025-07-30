"""
Test fixtures and utilities for project CRUD operations.

This module provides reusable test data fixtures, mock data generators,
and helper functions for authentication and tenant context setup.
"""

import pytest
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from unittest.mock import Mock, AsyncMock
import uuid
import random
import string

from app.models.project import (
    ProjectCreate, 
    ProjectUpdate, 
    ProjectResponse, 
    ProjectArchiveResponse,
    ProjectListResponse
)
from app.models.common import ProjectStatus, Priority


class TestDataGenerator:
    """Generator for test data with realistic variations."""
    
    @staticmethod
    def random_string(length: int = 10, prefix: str = "") -> str:
        """Generate a random string with optional prefix."""
        chars = string.ascii_letters + string.digits
        random_part = ''.join(random.choice(chars) for _ in range(length))
        return f"{prefix}{random_part}" if prefix else random_part
    
    @staticmethod
    def random_uuid() -> str:
        """Generate a random UUID string."""
        return str(uuid.uuid4())
    
    @staticmethod
    def random_email(domain: str = "example.com") -> str:
        """Generate a random email address."""
        username = TestDataGenerator.random_string(8).lower()
        return f"{username}@{domain}"
    
    @staticmethod
    def random_datetime(
        start_days_ago: int = 30, 
        end_days_ago: int = 0
    ) -> datetime:
        """Generate a random datetime within a range."""
        start = datetime.utcnow() - timedelta(days=start_days_ago)
        end = datetime.utcnow() - timedelta(days=end_days_ago)
        time_between = end - start
        random_time = start + timedelta(
            seconds=random.randint(0, int(time_between.total_seconds()))
        )
        return random_time


class ProjectFixtures:
    """Fixtures for project-related test data."""
    
    @staticmethod
    def create_project_data(
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[ProjectStatus] = None,
        priority: Optional[Priority] = None
    ) -> ProjectCreate:
        """Create a ProjectCreate instance with optional overrides."""
        return ProjectCreate(
            name=name or f"Test Project {TestDataGenerator.random_string(5)}",
            description=description or f"Test description {TestDataGenerator.random_string(10)}",
            status=status or random.choice(list(ProjectStatus)),
            priority=priority or random.choice(list(Priority))
        )
    
    @staticmethod
    def update_project_data(
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[ProjectStatus] = None,
        priority: Optional[Priority] = None
    ) -> ProjectUpdate:
        """Create a ProjectUpdate instance with optional overrides."""
        return ProjectUpdate(
            name=name,
            description=description,
            status=status,
            priority=priority
        )
    
    @staticmethod
    def project_response_data(
        project_id: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[ProjectStatus] = None,
        priority: Optional[Priority] = None,
        tenant_id: Optional[str] = None,
        created_by: Optional[str] = None,
        user_story_count: int = 0,
        test_case_count: int = 0,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        archived_at: Optional[datetime] = None,
        archived_by: Optional[str] = None
    ) -> ProjectResponse:
        """Create a ProjectResponse instance with optional overrides."""
        now = datetime.utcnow()
        return ProjectResponse(
            id=project_id or TestDataGenerator.random_uuid(),
            name=name or f"Test Project {TestDataGenerator.random_string(5)}",
            description=description or f"Test description {TestDataGenerator.random_string(10)}",
            status=status or ProjectStatus.ACTIVE,
            priority=priority or Priority.MEDIUM,
            user_story_count=user_story_count,
            test_case_count=test_case_count,
            created_by=created_by or TestDataGenerator.random_uuid(),
            created_at=created_at or TestDataGenerator.random_datetime(7, 1),
            updated_at=updated_at or TestDataGenerator.random_datetime(1, 0),
            archived_at=archived_at,
            archived_by=archived_by
        )
    
    @staticmethod
    def archive_response_data(
        project_id: Optional[str] = None,
        name: Optional[str] = None,
        archived_by: Optional[str] = None,
        archived_at: Optional[datetime] = None,
        message: Optional[str] = None
    ) -> ProjectArchiveResponse:
        """Create a ProjectArchiveResponse instance with optional overrides."""
        return ProjectArchiveResponse(
            id=project_id or TestDataGenerator.random_uuid(),
            name=name or f"Archived Project {TestDataGenerator.random_string(5)}",
            archived_by=archived_by or TestDataGenerator.random_uuid(),
            archived_at=archived_at or datetime.utcnow(),
            message=message or "Project has been successfully archived"
        )
    
    @staticmethod
    def project_list_response_data(
        projects: Optional[List[ProjectResponse]] = None,
        total: int = 0,
        page: int = 1,
        page_size: int = 50,
        has_next: bool = False,
        has_previous: bool = False,
        total_pages: int = 1
    ) -> ProjectListResponse:
        """Create a ProjectListResponse instance with optional overrides."""
        if projects is None:
            projects = []
        
        return ProjectListResponse(
            projects=projects,
            total=total or len(projects),
            page=page,
            page_size=page_size,
            has_next=has_next,
            has_previous=has_previous,
            total_pages=total_pages
        )
    
    @staticmethod
    def multiple_projects(
        count: int = 5,
        tenant_id: Optional[str] = None,
        created_by: Optional[str] = None,
        status_distribution: Optional[Dict[ProjectStatus, int]] = None
    ) -> List[ProjectResponse]:
        """Generate multiple project responses with realistic distribution."""
        if status_distribution is None:
            status_distribution = {
                ProjectStatus.ACTIVE: 3,
                ProjectStatus.DRAFT: 1,
                ProjectStatus.ARCHIVED: 1
            }
        
        projects = []
        tenant = tenant_id or TestDataGenerator.random_uuid()
        creator = created_by or TestDataGenerator.random_uuid()
        
        for status, status_count in status_distribution.items():
            for i in range(status_count):
                if len(projects) >= count:
                    break
                
                project = ProjectFixtures.project_response_data(
                    status=status,
                    created_by=creator,
                    user_story_count=random.randint(0, 20),
                    test_case_count=random.randint(0, 50)
                )
                projects.append(project)
        
        # Fill remaining slots with active projects
        while len(projects) < count:
            project = ProjectFixtures.project_response_data(
                status=ProjectStatus.ACTIVE,
                created_by=creator,
                user_story_count=random.randint(0, 20),
                test_case_count=random.randint(0, 50)
            )
            projects.append(project)
        
        return projects[:count]


class AuthFixtures:
    """Fixtures for authentication and authorization test data."""
    
    @staticmethod
    def user_context(
        uid: Optional[str] = None,
        email: Optional[str] = None,
        tenant_id: Optional[str] = None,
        role: str = "project_manager",
        email_verified: bool = True,
        custom_claims: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a user context for authenticated requests."""
        return {
            "uid": uid or TestDataGenerator.random_uuid(),
            "email": email or TestDataGenerator.random_email(),
            "email_verified": email_verified,
            "tenant_id": tenant_id or TestDataGenerator.random_uuid(),
            "role": role,
            "custom_claims": custom_claims or {},
            "token": f"mock-jwt-token-{TestDataGenerator.random_string(10)}"
        }
    
    @staticmethod
    def tenant_context(
        tenant_id: Optional[str] = None,
        user_role: str = "project_manager",
        is_super_admin: bool = False,
        can_access_all_tenants: bool = False
    ) -> Dict[str, Any]:
        """Create a tenant context for requests."""
        return {
            "tenant_id": tenant_id or TestDataGenerator.random_uuid(),
            "user_role": user_role,
            "is_super_admin": is_super_admin,
            "can_access_all_tenants": can_access_all_tenants
        }
    
    @staticmethod
    def role_contexts() -> Dict[str, Dict[str, Any]]:
        """Get user contexts for all roles."""
        base_tenant_id = TestDataGenerator.random_uuid()
        
        return {
            "viewer": {
                "user": AuthFixtures.user_context(
                    role="viewer", 
                    tenant_id=base_tenant_id
                ),
                "tenant": AuthFixtures.tenant_context(
                    tenant_id=base_tenant_id,
                    user_role="viewer"
                )
            },
            "qa_engineer": {
                "user": AuthFixtures.user_context(
                    role="qa_engineer", 
                    tenant_id=base_tenant_id
                ),
                "tenant": AuthFixtures.tenant_context(
                    tenant_id=base_tenant_id,
                    user_role="qa_engineer"
                )
            },
            "project_manager": {
                "user": AuthFixtures.user_context(
                    role="project_manager", 
                    tenant_id=base_tenant_id
                ),
                "tenant": AuthFixtures.tenant_context(
                    tenant_id=base_tenant_id,
                    user_role="project_manager"
                )
            },
            "tenant_admin": {
                "user": AuthFixtures.user_context(
                    role="tenant_admin", 
                    tenant_id=base_tenant_id
                ),
                "tenant": AuthFixtures.tenant_context(
                    tenant_id=base_tenant_id,
                    user_role="tenant_admin"
                )
            },
            "super_admin": {
                "user": AuthFixtures.user_context(
                    role="super_admin", 
                    tenant_id=base_tenant_id
                ),
                "tenant": AuthFixtures.tenant_context(
                    tenant_id=base_tenant_id,
                    user_role="super_admin",
                    is_super_admin=True,
                    can_access_all_tenants=True
                )
            }
        }


class FirestoreFixtures:
    """Fixtures for Firestore mock data and operations."""
    
    @staticmethod
    def mock_document(
        doc_id: str,
        data: Dict[str, Any],
        exists: bool = True
    ) -> Mock:
        """Create a mock Firestore document."""
        mock_doc = Mock()
        mock_doc.id = doc_id
        mock_doc.exists = exists
        mock_doc.to_dict.return_value = data if exists else None
        return mock_doc
    
    @staticmethod
    def mock_document_reference(
        doc_id: str,
        set_success: bool = True,
        update_success: bool = True,
        get_doc: Optional[Mock] = None
    ) -> Mock:
        """Create a mock Firestore document reference."""
        mock_doc_ref = Mock()
        mock_doc_ref.id = doc_id
        
        if set_success:
            mock_doc_ref.set = Mock()
        else:
            mock_doc_ref.set.side_effect = Exception("Firestore set failed")
        
        if update_success:
            mock_doc_ref.update = Mock()
        else:
            mock_doc_ref.update.side_effect = Exception("Firestore update failed")
        
        if get_doc:
            mock_doc_ref.get.return_value = get_doc
        else:
            mock_doc_ref.get.return_value = FirestoreFixtures.mock_document(
                doc_id, {}, exists=False
            )
        
        return mock_doc_ref
    
    @staticmethod
    def mock_collection(
        collection_name: str,
        documents: Optional[List[Mock]] = None,
        document_refs: Optional[Dict[str, Mock]] = None
    ) -> Mock:
        """Create a mock Firestore collection."""
        mock_collection = Mock()
        
        # Mock document() method
        if document_refs:
            def mock_document_method(doc_id=None):
                if doc_id is None:
                    # Auto-generate ID
                    new_id = TestDataGenerator.random_uuid()
                    return FirestoreFixtures.mock_document_reference(new_id)
                return document_refs.get(doc_id, FirestoreFixtures.mock_document_reference(doc_id))
            
            mock_collection.document.side_effect = mock_document_method
        else:
            mock_collection.document.return_value = FirestoreFixtures.mock_document_reference(
                TestDataGenerator.random_uuid()
            )
        
        # Mock query methods
        mock_collection.where.return_value = mock_collection
        mock_collection.order_by.return_value = mock_collection
        mock_collection.limit.return_value = mock_collection
        mock_collection.offset.return_value = mock_collection
        
        # Mock stream() method
        if documents:
            mock_collection.stream.return_value = documents
        else:
            mock_collection.stream.return_value = []
        
        return mock_collection
    
    @staticmethod
    def mock_firestore_client(
        collections: Optional[Dict[str, Mock]] = None
    ) -> Mock:
        """Create a mock Firestore client."""
        mock_client = Mock()
        
        if collections:
            def mock_collection_method(name):
                return collections.get(name, FirestoreFixtures.mock_collection(name))
            mock_client.collection.side_effect = mock_collection_method
        else:
            mock_client.collection.return_value = FirestoreFixtures.mock_collection("default")
        
        return mock_client


class TestUtilities:
    """Utility functions for test setup and validation."""
    
    @staticmethod
    def assert_project_response_valid(
        response: ProjectResponse,
        expected_fields: Optional[Dict[str, Any]] = None
    ):
        """Assert that a ProjectResponse has valid structure and optional field values."""
        # Check required fields exist
        assert response.id is not None
        assert response.name is not None
        assert response.description is not None
        assert response.status is not None
        assert response.priority is not None
        assert response.created_by is not None
        assert response.created_at is not None
        assert isinstance(response.user_story_count, int)
        assert isinstance(response.test_case_count, int)
        
        # Check field types
        assert isinstance(response.id, str)
        assert isinstance(response.name, str)
        assert isinstance(response.status, ProjectStatus)
        assert isinstance(response.priority, Priority)
        assert isinstance(response.created_at, datetime)
        
        # Check optional expected values
        if expected_fields:
            for field, expected_value in expected_fields.items():
                actual_value = getattr(response, field)
                assert actual_value == expected_value, f"Field {field}: expected {expected_value}, got {actual_value}"
    
    @staticmethod
    def assert_project_list_response_valid(
        response: ProjectListResponse,
        expected_count: Optional[int] = None,
        expected_page: Optional[int] = None,
        expected_page_size: Optional[int] = None
    ):
        """Assert that a ProjectListResponse has valid structure."""
        # Check required fields
        assert isinstance(response.projects, list)
        assert isinstance(response.total, int)
        assert isinstance(response.page, int)
        assert isinstance(response.page_size, int)
        assert isinstance(response.has_next, bool)
        assert isinstance(response.has_previous, bool)
        assert isinstance(response.total_pages, int)
        
        # Check constraints
        assert response.total >= 0
        assert response.page >= 1
        assert response.page_size >= 1
        assert response.total_pages >= 0
        
        # Check expected values
        if expected_count is not None:
            assert len(response.projects) == expected_count
        if expected_page is not None:
            assert response.page == expected_page
        if expected_page_size is not None:
            assert response.page_size == expected_page_size
        
        # Validate each project in the list
        for project in response.projects:
            TestUtilities.assert_project_response_valid(project)
    
    @staticmethod
    def create_mock_service_methods(
        create_return: Optional[ProjectResponse] = None,
        get_return: Optional[ProjectResponse] = None,
        list_return: Optional[List[ProjectResponse]] = None,
        update_return: Optional[ProjectResponse] = None,
        archive_return: Optional[ProjectArchiveResponse] = None,
        create_exception: Optional[Exception] = None,
        get_exception: Optional[Exception] = None,
        list_exception: Optional[Exception] = None,
        update_exception: Optional[Exception] = None,
        archive_exception: Optional[Exception] = None
    ) -> Dict[str, AsyncMock]:
        """Create mock service methods with configurable returns and exceptions."""
        mocks = {}
        
        # Create project mock
        mock_create = AsyncMock()
        if create_exception:
            mock_create.side_effect = create_exception
        else:
            mock_create.return_value = create_return or ProjectFixtures.project_response_data()
        mocks['create_project'] = mock_create
        
        # Get project mock
        mock_get = AsyncMock()
        if get_exception:
            mock_get.side_effect = get_exception
        else:
            mock_get.return_value = get_return
        mocks['get_project'] = mock_get
        
        # List projects mock
        mock_list = AsyncMock()
        if list_exception:
            mock_list.side_effect = list_exception
        else:
            mock_list.return_value = list_return or []
        mocks['list_projects'] = mock_list
        
        # Update project mock
        mock_update = AsyncMock()
        if update_exception:
            mock_update.side_effect = update_exception
        else:
            mock_update.return_value = update_return
        mocks['update_project'] = mock_update
        
        # Archive project mock
        mock_archive = AsyncMock()
        if archive_exception:
            mock_archive.side_effect = archive_exception
        else:
            mock_archive.return_value = archive_return
        mocks['archive_project'] = mock_archive
        
        return mocks
    
    @staticmethod
    def validate_firestore_call_args(
        mock_method: Mock,
        expected_calls: int = 1,
        expected_args: Optional[List[Any]] = None,
        expected_kwargs: Optional[Dict[str, Any]] = None
    ):
        """Validate that a Firestore mock method was called with expected arguments."""
        assert mock_method.call_count == expected_calls, f"Expected {expected_calls} calls, got {mock_method.call_count}"
        
        if expected_args is not None:
            call_args = mock_method.call_args[0]
            assert call_args == tuple(expected_args), f"Expected args {expected_args}, got {call_args}"
        
        if expected_kwargs is not None:
            call_kwargs = mock_method.call_args[1]
            for key, expected_value in expected_kwargs.items():
                assert key in call_kwargs, f"Expected kwarg {key} not found in call"
                assert call_kwargs[key] == expected_value, f"Expected {key}={expected_value}, got {call_kwargs[key]}"


# Pytest fixtures for easy reuse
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