"""
Firestore seeding service for Qualix platform.

This service provides methods to seed Firestore collections with dummy data
for development and testing purposes.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from firebase_admin import firestore
import logging

logger = logging.getLogger(__name__)


class SeedService:
    """Service for seeding Firestore collections with dummy data."""
    
    def __init__(self):
        """Initialize the seed service."""
        self.db = firestore.client()
    
    async def seed_tenant(self, tenant_id: str = "demo_tenant") -> bool:
        """
        Seed the tenants collection with dummy data.
        
        Args:
            tenant_id: ID for the tenant document
            
        Returns:
            True if successful, False otherwise
        """
        data = {
            "id": tenant_id,
            "name": "Demo Company",
            "description": "Sample tenant for development and testing",
            "status": "active",
            "subscription_plan": "enterprise",
            "max_users": 100,
            "max_projects": 50,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "settings": {
                "allow_ai_generation": True,
                "max_test_cases_per_story": 10,
                "require_approval": True
            }
        }
        
        return await self._create_document("tenants", tenant_id, data)
    
    async def seed_user(self, user_id: str = "demo_user_001", tenant_id: str = "demo_tenant") -> bool:
        """
        Seed the users collection with dummy data.
        
        Args:
            user_id: ID for the user document
            tenant_id: ID of the tenant this user belongs to
            
        Returns:
            True if successful, False otherwise
        """
        data = {
            "uid": user_id,
            "email": "qa@democompany.com",
            "display_name": "Demo QA Engineer",
            "role": "qa_engineer",
            "tenant_id": tenant_id,
            "status": "active",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "last_login": datetime.now(timezone.utc),
            "preferences": {
                "email_notifications": True,
                "theme": "light",
                "timezone": "UTC"
            }
        }
        
        return await self._create_document("users", user_id, data)
    
    async def seed_project(
        self, 
        project_id: str = "demo_project_001", 
        tenant_id: str = "demo_tenant",
        created_by: str = "demo_user_001"
    ) -> bool:
        """
        Seed the projects collection with dummy data.
        
        Args:
            project_id: ID for the project document
            tenant_id: ID of the tenant this project belongs to
            created_by: ID of the user who created this project
            
        Returns:
            True if successful, False otherwise
        """
        data = {
            "id": project_id,
            "name": "E-commerce Platform",
            "description": "Sample project for testing the user authentication and shopping cart functionality",
            "status": "active",
            "priority": "high",
            "tenant_id": tenant_id,
            "created_by": created_by,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "tags": ["ecommerce", "authentication", "shopping"],
            "metadata": {
                "estimated_duration": "3 months",
                "team_size": 5,
                "technology_stack": ["React", "FastAPI", "Firebase"]
            }
        }
        
        return await self._create_document("projects", project_id, data)
    
    async def seed_user_story(
        self,
        story_id: str = "demo_story_001",
        project_id: str = "demo_project_001",
        tenant_id: str = "demo_tenant",
        created_by: str = "demo_user_001"
    ) -> bool:
        """
        Seed the user-stories collection with dummy data.
        
        Args:
            story_id: ID for the user story document
            project_id: ID of the project this story belongs to
            tenant_id: ID of the tenant this story belongs to
            created_by: ID of the user who created this story
            
        Returns:
            True if successful, False otherwise
        """
        data = {
            "id": story_id,
            "title": "User Login Flow",
            "description": "As a registered user, I want to log into the platform using my email and password so that I can access my account and make purchases.",
            "acceptance_criteria": [
                "Given valid credentials, when I submit the login form, then I should be redirected to the dashboard",
                "Given invalid credentials, when I submit the login form, then I should see an error message",
                "Given I forgot my password, when I click 'Forgot Password', then I should receive a reset email",
                "Given I'm already logged in, when I visit the login page, then I should be redirected to the dashboard"
            ],
            "project_id": project_id,
            "status": "ready",
            "priority": "high",
            "story_points": 8,
            "tenant_id": tenant_id,
            "created_by": created_by,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "tags": ["authentication", "login", "security"],
            "metadata": {
                "epic": "User Authentication",
                "sprint": "Sprint 1"
            }
        }
        
        return await self._create_document("user-stories", story_id, data)
    
    async def seed_test_case(
        self,
        test_case_id: str = "demo_testcase_001",
        user_story_id: str = "demo_story_001",
        tenant_id: str = "demo_tenant",
        created_by: str = "demo_user_001"
    ) -> bool:
        """
        Seed the test-cases collection with dummy data.
        
        Args:
            test_case_id: ID for the test case document
            user_story_id: ID of the user story this test case belongs to
            tenant_id: ID of the tenant this test case belongs to
            created_by: ID of the user who created this test case
            
        Returns:
            True if successful, False otherwise
        """
        data = {
            "id": test_case_id,
            "title": "Successful User Login",
            "description": "Verify that a registered user can successfully log into the platform with valid credentials",
            "preconditions": "User account exists with email 'test@example.com' and password 'TestPass123!'",
            "test_steps": [
                {
                    "step_number": 1,
                    "action": "Navigate to the login page",
                    "expected_result": "Login form is displayed with email and password fields"
                },
                {
                    "step_number": 2,
                    "action": "Enter valid email 'test@example.com' in the email field",
                    "expected_result": "Email is entered correctly in the field"
                },
                {
                    "step_number": 3,
                    "action": "Enter valid password 'TestPass123!' in the password field",
                    "expected_result": "Password is masked and entered correctly"
                },
                {
                    "step_number": 4,
                    "action": "Click the 'Login' button",
                    "expected_result": "User is authenticated and redirected to dashboard"
                }
            ],
            "expected_result": "User successfully logs in and is redirected to the main dashboard with welcome message",
            "user_story_id": user_story_id,
            "status": "approved",
            "priority": "high",
            "test_type": "functional",
            "tags": ["login", "authentication", "positive-test"],
            "tenant_id": tenant_id,
            "created_by": created_by,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "reviewed_by": created_by,
            "reviewed_at": datetime.now(timezone.utc),
            "metadata": {
                "automation_status": "manual",
                "estimated_execution_time": "5 minutes"
            }
        }
        
        return await self._create_document("test-cases", test_case_id, data)
    
    async def seed_all_collections(self) -> Dict[str, bool]:
        """
        Seed all collections with dummy data.
        
        Returns:
            Dictionary with collection names as keys and success status as values
        """
        results = {}
        
        # Seed in dependency order
        results["tenants"] = await self.seed_tenant()
        results["users"] = await self.seed_user()
        results["projects"] = await self.seed_project()
        results["user-stories"] = await self.seed_user_story()
        results["test-cases"] = await self.seed_test_case()
        
        return results
    
    async def check_collection_exists(self, collection_name: str) -> bool:
        """
        Check if a collection exists and has documents.
        
        Args:
            collection_name: Name of the collection to check
            
        Returns:
            True if collection exists with documents, False otherwise
        """
        try:
            collection_ref = self.db.collection(collection_name)
            docs = collection_ref.limit(1).get()
            return len(docs) > 0
        except Exception as e:
            logger.error(f"Error checking collection {collection_name}: {e}")
            return False
    
    async def get_collection_stats(self) -> Dict[str, int]:
        """
        Get document count for each collection.
        
        Returns:
            Dictionary with collection names as keys and document counts as values
        """
        collections = ["tenants", "users", "projects", "user-stories", "test-cases"]
        stats = {}
        
        for collection_name in collections:
            try:
                collection_ref = self.db.collection(collection_name)
                docs = collection_ref.get()
                stats[collection_name] = len(docs)
            except Exception as e:
                logger.error(f"Error getting stats for {collection_name}: {e}")
                stats[collection_name] = 0
        
        return stats
    
    async def _create_document(self, collection_name: str, document_id: str, data: Dict[str, Any]) -> bool:
        """
        Create a document in Firestore if it doesn't already exist.
        
        Args:
            collection_name: Name of the collection
            document_id: ID for the document
            data: Document data
            
        Returns:
            True if successful, False otherwise
        """
        try:
            doc_ref = self.db.collection(collection_name).document(document_id)
            doc = doc_ref.get()
            
            if doc.exists:
                logger.info(f"Document '{document_id}' already exists in '{collection_name}' collection")
                return True
            
            doc_ref.set(data)
            logger.info(f"Created document '{document_id}' in '{collection_name}' collection")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create document '{document_id}' in '{collection_name}': {e}")
            return False