#!/usr/bin/env python3
"""
Firestore Database Seeding Script for Qualix Platform

This script creates initial dummy data for all Firestore collections to trigger
collection creation and provide sample data for development and testing.

Usage:
    cd backend
    python -m scripts.seed_firestore

Requirements:
    - Firebase Admin SDK initialized
    - Firestore database accessible
    - Python environment with required dependencies
"""

import asyncio
import sys
import os
from datetime import datetime, timezone
from typing import Dict, Any

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from firebase_admin import firestore
from app.middleware.auth_middleware import initialize_firebase


def get_firestore_client():
    """Initialize and return Firestore client."""
    initialize_firebase()
    return firestore.client()


def create_tenant_data() -> Dict[str, Any]:
    """Create dummy tenant data."""
    return {
        "id": "demo_tenant",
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


def create_user_data() -> Dict[str, Any]:
    """Create dummy user data."""
    return {
        "uid": "demo_user_001",
        "email": "qa@democompany.com",
        "display_name": "Demo QA Engineer",
        "role": "qa_engineer",
        "tenant_id": "demo_tenant",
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


def create_project_data() -> Dict[str, Any]:
    """Create dummy project data."""
    return {
        "id": "demo_project_001",
        "name": "E-commerce Platform",
        "description": "Sample project for testing the user authentication and shopping cart functionality",
        "status": "active",
        "priority": "high",
        "tenant_id": "demo_tenant",
        "created_by": "demo_user_001",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "tags": ["ecommerce", "authentication", "shopping"],
        "metadata": {
            "estimated_duration": "3 months",
            "team_size": 5,
            "technology_stack": ["React", "FastAPI", "Firebase"]
        }
    }


def create_user_story_data() -> Dict[str, Any]:
    """Create dummy user story data."""
    return {
        "id": "demo_story_001",
        "title": "User Login Flow",
        "description": "As a registered user, I want to log into the platform using my email and password so that I can access my account and make purchases.",
        "acceptance_criteria": [
            "Given valid credentials, when I submit the login form, then I should be redirected to the dashboard",
            "Given invalid credentials, when I submit the login form, then I should see an error message",
            "Given I forgot my password, when I click 'Forgot Password', then I should receive a reset email",
            "Given I'm already logged in, when I visit the login page, then I should be redirected to the dashboard"
        ],
        "project_id": "demo_project_001",
        "status": "ready",
        "priority": "high",
        "story_points": 8,
        "tenant_id": "demo_tenant",
        "created_by": "demo_user_001",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "tags": ["authentication", "login", "security"],
        "metadata": {
            "epic": "User Authentication",
            "sprint": "Sprint 1"
        }
    }


def create_test_case_data() -> Dict[str, Any]:
    """Create dummy test case data."""
    return {
        "id": "demo_testcase_001",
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
        "user_story_id": "demo_story_001",
        "status": "approved",
        "priority": "high",
        "test_type": "functional",
        "tags": ["login", "authentication", "positive-test"],
        "tenant_id": "demo_tenant",
        "created_by": "demo_user_001",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "reviewed_by": "demo_user_001",
        "reviewed_at": datetime.now(timezone.utc),
        "metadata": {
            "automation_status": "manual",
            "estimated_execution_time": "5 minutes"
        }
    }


async def seed_collection(db, collection_name: str, document_id: str, data: Dict[str, Any]) -> bool:
    """
    Seed a single document in a Firestore collection.
    
    Args:
        db: Firestore client
        collection_name: Name of the collection
        document_id: ID for the document
        data: Document data
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Check if document already exists
        doc_ref = db.collection(collection_name).document(document_id)
        doc = doc_ref.get()
        
        if doc.exists:
            print(f"✓ Document '{document_id}' already exists in '{collection_name}' collection")
            return True
        
        # Create the document
        doc_ref.set(data)
        print(f"✓ Created document '{document_id}' in '{collection_name}' collection")
        return True
        
    except Exception as e:
        print(f"✗ Failed to create document '{document_id}' in '{collection_name}': {e}")
        return False


async def seed_all_collections():
    """Seed all Firestore collections with dummy data."""
    print("🌱 Starting Firestore seeding process...")
    print("=" * 50)
    
    # Initialize Firestore client
    try:
        db = get_firestore_client()
        print("✓ Firestore client initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize Firestore client: {e}")
        return False
    
    # Define collections and their data
    collections_to_seed = [
        ("tenants", "demo_tenant", create_tenant_data()),
        ("users", "demo_user_001", create_user_data()),
        ("projects", "demo_project_001", create_project_data()),
        ("user-stories", "demo_story_001", create_user_story_data()),
        ("test-cases", "demo_testcase_001", create_test_case_data()),
    ]
    
    success_count = 0
    total_count = len(collections_to_seed)
    
    # Seed each collection
    for collection_name, doc_id, data in collections_to_seed:
        success = await seed_collection(db, collection_name, doc_id, data)
        if success:
            success_count += 1
    
    print("=" * 50)
    print(f"🎉 Seeding completed: {success_count}/{total_count} collections seeded successfully")
    
    if success_count == total_count:
        print("\n✅ All collections have been seeded with dummy data!")
        print("\nYou can now:")
        print("- View the data in Firebase Console")
        print("- Test API endpoints with the seeded data")
        print("- Use the frontend with sample data")
        return True
    else:
        print(f"\n⚠️  {total_count - success_count} collections failed to seed")
        return False


async def verify_collections():
    """Verify that all collections exist and contain data."""
    print("\n🔍 Verifying seeded collections...")
    print("-" * 30)
    
    try:
        db = get_firestore_client()
        
        collections = ["tenants", "users", "projects", "user-stories", "test-cases"]
        
        for collection_name in collections:
            try:
                # Get collection reference and count documents
                collection_ref = db.collection(collection_name)
                docs = collection_ref.limit(1).get()
                
                if docs:
                    print(f"✓ Collection '{collection_name}' exists with data")
                else:
                    print(f"⚠️  Collection '{collection_name}' exists but is empty")
                    
            except Exception as e:
                print(f"✗ Error checking collection '{collection_name}': {e}")
                
    except Exception as e:
        print(f"✗ Failed to verify collections: {e}")


def main():
    """Main function to run the seeding process."""
    print("Qualix Firestore Seeding Script")
    print("================================")
    
    try:
        # Run the seeding process
        success = asyncio.run(seed_all_collections())
        
        if success:
            # Verify the results
            asyncio.run(verify_collections())
            
            print("\n🚀 Database seeding completed successfully!")
            print("\nNext steps:")
            print("1. Start the FastAPI backend: uvicorn app.main:app --reload")
            print("2. Start the React frontend: npm start")
            print("3. Test the API endpoints at http://localhost:8000/docs")
            
        else:
            print("\n❌ Database seeding failed. Please check the errors above.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Seeding process interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n💥 Unexpected error during seeding: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()