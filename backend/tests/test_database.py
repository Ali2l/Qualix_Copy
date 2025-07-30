"""
Test database setup and cleanup utilities.

This module provides utilities for setting up and cleaning up test data
in Firestore emulator for integration testing.
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from contextlib import asynccontextmanager
import firebase_admin
from firebase_admin import firestore, credentials
import pytest

from app.models.project import ProjectResponse
from app.models.common import ProjectStatus, Priority
from .fixtures import TestDataGenerator, ProjectFixtures, AuthFixtures


class TestDatabaseManager:
    """Manager for test database operations."""
    
    def __init__(self):
        """Initialize the test database manager."""
        self.db = None
        self.app = None
        self._setup_firebase()
    
    def _setup_firebase(self):
        """Setup Firebase for testing."""
        # Set environment variables for Firestore emulator
        os.environ["FIRESTORE_EMULATOR_HOST"] = "localhost:8080"
        os.environ["FIREBASE_PROJECT_ID"] = "test-project"
        
        # Initialize Firebase app if not already done
        if not firebase_admin._apps:
            # Use application default credentials for emulator
            self.app = firebase_admin.initialize_app(
                project_id="test-project"
            )
        else:
            self.app = firebase_admin.get_app()
        
        self.db = firestore.client()
    
    async def cleanup_all_collections(self):
        """Clean up all test collections."""
        collections = ["projects", "user-stories", "test-cases", "tenants", "users"]
        
        for collection_name in collections:
            await self._delete_collection(collection_name)
    
    async def _delete_collection(self, collection_name: str, batch_size: int = 100):
        """Delete all documents in a collection."""
        collection_ref = self.db.collection(collection_name)
        
        while True:
            # Get a batch of documents
            docs = collection_ref.limit(batch_size).stream()
            doc_list = list(docs)
            
            if not doc_list:
                break
            
            # Delete the batch
            batch = self.db.batch()
            for doc in doc_list:
                batch.delete(doc.reference)
            batch.commit()
    
    async def seed_projects(
        self, 
        tenant_id: str,
        user_id: str,
        count: int = 5,
        status_distribution: Optional[Dict[ProjectStatus, int]] = None
    ) -> List[str]:
        """Seed test projects and return their IDs."""
        if status_distribution is None:
            status_distribution = {
                ProjectStatus.ACTIVE: 3,
                ProjectStatus.DRAFT: 1,
                ProjectStatus.ARCHIVED: 1
            }
        
        project_ids = []
        projects_collection = self.db.collection("projects")
        
        for status, status_count in status_distribution.items():
            for i in range(status_count):
                if len(project_ids) >= count:
                    break
                
                # Create project data
                project_data = {
                    "name": f"Test Project {TestDataGenerator.random_string(5)}",
                    "description": f"Test description {TestDataGenerator.random_string(10)}",
                    "status": status.value,
                    "priority": Priority.MEDIUM.value,
                    "tenant_id": tenant_id,
                    "created_by": user_id,
                    "created_at": TestDataGenerator.random_datetime(7, 1),
                    "updated_at": TestDataGenerator.random_datetime(1, 0),
                    "user_story_count": 0,
                    "test_case_count": 0
                }
                
                # Add archived fields if needed
                if status == ProjectStatus.ARCHIVED:
                    project_data.update({
                        "archived_at": TestDataGenerator.random_datetime(1, 0),
                        "archived_by": user_id
                    })
                
                # Create document
                doc_ref = projects_collection.document()
                doc_ref.set(project_data)
                project_ids.append(doc_ref.id)
        
        return project_ids
    
    async def seed_tenant_data(
        self, 
        tenant_id: str,
        admin_user_id: str,
        project_count: int = 5
    ) -> Dict[str, List[str]]:
        """Seed complete tenant data including projects."""
        # Create tenant document
        tenant_data = {
            "id": tenant_id,
            "name": f"Test Tenant {TestDataGenerator.random_string(5)}",
            "created_at": TestDataGenerator.random_datetime(30, 1),
            "admin_user_id": admin_user_id,
            "status": "active"
        }
        
        tenant_ref = self.db.collection("tenants").document(tenant_id)
        tenant_ref.set(tenant_data)
        
        # Create admin user document
        user_data = {
            "id": admin_user_id,
            "email": TestDataGenerator.random_email(),
            "tenant_id": tenant_id,
            "role": "tenant_admin",
            "created_at": TestDataGenerator.random_datetime(30, 1),
            "status": "active"
        }
        
        user_ref = self.db.collection("users").document(admin_user_id)
        user_ref.set(user_data)
        
        # Seed projects
        project_ids = await self.seed_projects(tenant_id, admin_user_id, project_count)
        
        return {
            "tenant_id": [tenant_id],
            "user_ids": [admin_user_id],
            "project_ids": project_ids
        }
    
    async def get_project_by_id(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get a project by ID from the test database."""
        doc_ref = self.db.collection("projects").document(project_id)
        doc = doc_ref.get()
        
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        return None
    
    async def get_projects_by_tenant(self, tenant_id: str) -> List[Dict[str, Any]]:
        """Get all projects for a tenant from the test database."""
        projects_ref = self.db.collection("projects")
        query = projects_ref.where("tenant_id", "==", tenant_id)
        docs = query.stream()
        
        projects = []
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            projects.append(data)
        
        return projects
    
    async def update_project(self, project_id: str, updates: Dict[str, Any]) -> bool:
        """Update a project in the test database."""
        try:
            doc_ref = self.db.collection("projects").document(project_id)
            doc_ref.update(updates)
            return True
        except Exception:
            return False
    
    async def delete_project(self, project_id: str) -> bool:
        """Delete a project from the test database."""
        try:
            doc_ref = self.db.collection("projects").document(project_id)
            doc_ref.delete()
            return True
        except Exception:
            return False
    
    async def verify_tenant_isolation(
        self, 
        tenant_id: str, 
        other_tenant_id: str
    ) -> Dict[str, bool]:
        """Verify that tenant isolation is working correctly."""
        # Get projects for both tenants
        tenant_projects = await self.get_projects_by_tenant(tenant_id)
        other_tenant_projects = await self.get_projects_by_tenant(other_tenant_id)
        
        # Check that no projects are shared between tenants
        tenant_project_ids = {p["id"] for p in tenant_projects}
        other_tenant_project_ids = {p["id"] for p in other_tenant_projects}
        
        return {
            "tenant_has_projects": len(tenant_projects) > 0,
            "other_tenant_has_projects": len(other_tenant_projects) > 0,
            "no_shared_projects": len(tenant_project_ids & other_tenant_project_ids) == 0,
            "all_tenant_projects_isolated": all(
                p["tenant_id"] == tenant_id for p in tenant_projects
            ),
            "all_other_tenant_projects_isolated": all(
                p["tenant_id"] == other_tenant_id for p in other_tenant_projects
            )
        }


class TestDatabaseFixture:
    """Fixture class for test database operations."""
    
    def __init__(self):
        """Initialize the test database fixture."""
        self.manager = TestDatabaseManager()
        self.created_resources = {
            "tenants": [],
            "users": [],
            "projects": []
        }
    
    async def setup_tenant_scenario(
        self, 
        tenant_count: int = 2,
        projects_per_tenant: int = 3
    ) -> Dict[str, Any]:
        """Set up a multi-tenant test scenario."""
        scenario_data = {
            "tenants": [],
            "users": [],
            "projects": {}
        }
        
        for i in range(tenant_count):
            tenant_id = f"test-tenant-{i+1:03d}"
            admin_user_id = f"test-admin-{i+1:03d}"
            
            # Seed tenant data
            tenant_data = await self.manager.seed_tenant_data(
                tenant_id, 
                admin_user_id, 
                projects_per_tenant
            )
            
            # Track created resources
            self.created_resources["tenants"].extend(tenant_data["tenant_id"])
            self.created_resources["users"].extend(tenant_data["user_ids"])
            self.created_resources["projects"].extend(tenant_data["project_ids"])
            
            # Add to scenario data
            scenario_data["tenants"].append({
                "id": tenant_id,
                "admin_user_id": admin_user_id
            })
            scenario_data["users"].append({
                "id": admin_user_id,
                "tenant_id": tenant_id,
                "role": "tenant_admin"
            })
            scenario_data["projects"][tenant_id] = tenant_data["project_ids"]
        
        return scenario_data
    
    async def setup_single_tenant_scenario(
        self, 
        tenant_id: Optional[str] = None,
        admin_user_id: Optional[str] = None,
        project_count: int = 5
    ) -> Dict[str, Any]:
        """Set up a single tenant test scenario."""
        tenant_id = tenant_id or "test-tenant-001"
        admin_user_id = admin_user_id or "test-admin-001"
        
        tenant_data = await self.manager.seed_tenant_data(
            tenant_id, 
            admin_user_id, 
            project_count
        )
        
        # Track created resources
        self.created_resources["tenants"].extend(tenant_data["tenant_id"])
        self.created_resources["users"].extend(tenant_data["user_ids"])
        self.created_resources["projects"].extend(tenant_data["project_ids"])
        
        return {
            "tenant_id": tenant_id,
            "admin_user_id": admin_user_id,
            "project_ids": tenant_data["project_ids"]
        }
    
    async def cleanup(self):
        """Clean up all created test resources."""
        await self.manager.cleanup_all_collections()
        self.created_resources = {
            "tenants": [],
            "users": [],
            "projects": []
        }


# Context manager for test database operations
@asynccontextmanager
async def test_database():
    """Context manager for test database setup and cleanup."""
    fixture = TestDatabaseFixture()
    try:
        yield fixture
    finally:
        await fixture.cleanup()


# Pytest fixtures
@pytest.fixture
async def test_db_manager():
    """Provide a test database manager."""
    manager = TestDatabaseManager()
    yield manager
    await manager.cleanup_all_collections()


@pytest.fixture
async def test_db_fixture():
    """Provide a test database fixture with automatic cleanup."""
    async with test_database() as fixture:
        yield fixture


@pytest.fixture
async def single_tenant_scenario(test_db_fixture):
    """Provide a single tenant test scenario."""
    return await test_db_fixture.setup_single_tenant_scenario()


@pytest.fixture
async def multi_tenant_scenario(test_db_fixture):
    """Provide a multi-tenant test scenario."""
    return await test_db_fixture.setup_tenant_scenario(tenant_count=3, projects_per_tenant=5)


# Utility functions for test database operations
async def wait_for_firestore_emulator(host: str = "localhost", port: int = 8080, timeout: int = 30):
    """Wait for Firestore emulator to be ready."""
    import socket
    import time
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                return True
        except Exception:
            pass
        
        await asyncio.sleep(0.5)
    
    return False


def is_firestore_emulator_available() -> bool:
    """Check if Firestore emulator is available."""
    return "FIRESTORE_EMULATOR_HOST" in os.environ


def skip_if_no_emulator():
    """Pytest decorator to skip tests if Firestore emulator is not available."""
    return pytest.mark.skipif(
        not is_firestore_emulator_available(),
        reason="Firestore emulator not available"
    )