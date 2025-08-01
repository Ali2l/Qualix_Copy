#!/usr/bin/env python3
"""
Simple Firestore Data Seeding Script for Qualix Platform

This is a synchronous version of the seeding script that's easier to run
and doesn't require async/await.

Usage:
    python seed_firestore_simple.py
"""

import os
import sys
import uuid
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add the parent directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import firebase_admin
from firebase_admin import firestore, credentials
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def initialize_firebase():
    """Initialize Firebase Admin SDK."""
    if firebase_admin._apps:
        return
    
    try:
        project_id = os.getenv("FIREBASE_PROJECT_ID", "qualix-app-54546")
        service_account_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        if service_account_path and os.path.exists(service_account_path):
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred)
            print(f"✅ Firebase initialized with service account (project: {project_id})")
        else:
            # Try default credentials
            cred = credentials.ApplicationDefault()
            firebase_admin.initialize_app(cred)
            print(f"✅ Firebase initialized with default credentials (project: {project_id})")
            
    except Exception as e:
        print(f"❌ Firebase initialization failed: {e}")
        sys.exit(1)

def generate_uuid() -> str:
    """Generate a UUID string."""
    return str(uuid.uuid4())

def generate_timestamp(days_ago: int = 0) -> str:
    """Generate ISO 8601 timestamp."""
    date = datetime.utcnow() - timedelta(days=days_ago)
    return date.isoformat() + 'Z'

def random_date_between(start_days_ago: int, end_days_ago: int) -> str:
    """Generate random date between two points in the past."""
    days_ago = random.randint(end_days_ago, start_days_ago)
    return generate_timestamp(days_ago)

def clear_collection(db, collection_name: str):
    """Clear all documents from a collection."""
    print(f"🧹 Clearing {collection_name} collection...")
    collection_ref = db.collection(collection_name)
    docs = collection_ref.stream()
    
    count = 0
    for doc in docs:
        doc.reference.delete()
        count += 1
    
    print(f"   Cleared {count} documents from {collection_name}")

def seed_collection_batch(db, collection_name: str, documents: List[Dict[str, Any]]):
    """Seed a collection using batch writes."""
    print(f"📝 Seeding {collection_name} with {len(documents)} documents...")
    
    collection_ref = db.collection(collection_name)
    
    # Process in batches of 500 (Firestore limit)
    batch_size = 500
    for i in range(0, len(documents), batch_size):
        batch = db.batch()
        batch_docs = documents[i:i + batch_size]
        
        for doc_data in batch_docs:
            doc_ref = collection_ref.document(doc_data["id"])
            batch.set(doc_ref, doc_data)
        
        batch.commit()
        print(f"   Committed batch {i//batch_size + 1} ({len(batch_docs)} documents)")
    
    print(f"✅ Successfully seeded {len(documents)} documents in {collection_name}")

def main():
    """Main seeding function."""
    print("🌱 Starting Firestore data seeding...")
    print("=" * 60)
    
    # Initialize Firebase
    initialize_firebase()
    db = firestore.client()
    
    # Tenant IDs for multi-tenancy
    tenant_ids = ["tenant-001", "tenant-002", "tenant-003"]
    
    # Clear existing data
    collections_to_clear = [
        'projects', 'user_stories', 'generated_testcases', 
        'users', 'requests', 'sprint_mappings', 'releases'
    ]
    
    for collection_name in collections_to_clear:
        clear_collection(db, collection_name)
    
    print()
    
    # Generate Projects (18 projects)
    print("🎲 Generating projects...")
    projects = []
    project_names = [
        "E-commerce Platform", "Mobile Banking App", "CRM System", 
        "Analytics Dashboard", "Healthcare Portal", "Learning Management System",
        "Inventory Management", "Social Media Platform", "Travel Booking System",
        "Real Estate Portal", "Food Delivery App", "Fitness Tracker",
        "Project Management Tool", "Video Streaming Service", "IoT Dashboard",
        "Financial Trading Platform", "HR Management System", "Supply Chain Manager"
    ]
    
    for i, name in enumerate(project_names):
        project = {
            "id": generate_uuid(),
            "name": name,
            "description": f"A comprehensive {name.lower()} with advanced features and modern architecture",
            "status": random.choice(["active", "archived"]),
            "priority": random.choice(["high", "medium", "low"]),
            "tenant_id": random.choice(tenant_ids),
            "team_size": random.randint(3, 15),
            "created_at": random_date_between(365, 30)
        }
        projects.append(project)
    
    # Generate User Stories (15-20 per project)
    print("🎲 Generating user stories...")
    user_stories = []
    story_templates = [
        "User Authentication and Login",
        "Password Reset Functionality", 
        "User Profile Management",
        "Data Export and Import",
        "Search and Filter Features",
        "Notification System",
        "Mobile Responsiveness",
        "Security and Permissions",
        "Analytics and Reporting",
        "Integration with Third-party Services"
    ]
    
    story_counter = 1
    for project in projects:
        stories_per_project = random.randint(15, 20)
        for i in range(stories_per_project):
            template = random.choice(story_templates)
            story = {
                "id": f"US-{story_counter:04d}",
                "project_id": project["id"],
                "title": f"{template} - {project['name']}",
                "summary": f"Implement {template.lower()} for the {project['name'].lower()}",
                "description": f"As a user, I want {template.lower()} so that I can effectively use the {project['name'].lower()} system.",
                "status": random.choice(["done", "in_progress", "todo"]),
                "sprint": f"Sprint {random.randint(1, 6)}",
                "release": f"v{random.randint(1, 3)}.{random.randint(0, 2)}",
                "cleaned": random.choice([True, False]),
                "priority": random.choice(["low", "medium", "high", "critical"]),
                "tenant_id": project["tenant_id"],
                "created_at": random_date_between(180, 1)
            }
            user_stories.append(story)
            story_counter += 1
    
    # Generate Test Cases (10-20 per user story)
    print("🎲 Generating test cases...")
    test_cases = []
    test_counter = 1
    
    for story in user_stories:
        test_cases_per_story = random.randint(10, 20)
        for i in range(test_cases_per_story):
            test_case = {
                "id": f"TC-{test_counter:05d}",
                "user_story_id": story["id"],
                "project_id": story["project_id"],
                "title": f"Test case for {story['title'][:40]}...",
                "steps": [
                    "Navigate to the relevant page",
                    "Perform the required action",
                    "Verify the expected behavior",
                    "Check for any error conditions"
                ],
                "expected_result": f"The system should behave as specified in {story['id']}",
                "status": random.choice(["valid", "invalid"]),
                "approved": random.choice([True, False]),
                "tenant_id": story["tenant_id"],
                "created_at": random_date_between(90, 1)
            }
            test_cases.append(test_case)
            test_counter += 1
    
    # Generate Users (15 users)
    print("🎲 Generating users...")
    users = []
    user_data = [
        {"name": "John Smith", "email": "john.smith@qualix.com", "role": "super_admin"},
        {"name": "Sarah Johnson", "email": "sarah.johnson@qualix.com", "role": "tenant_admin"},
        {"name": "Mike Wilson", "email": "mike.wilson@qualix.com", "role": "project_manager"},
        {"name": "Emily Davis", "email": "emily.davis@qualix.com", "role": "project_manager"},
        {"name": "David Brown", "email": "david.brown@qualix.com", "role": "qa_engineer"},
        {"name": "Lisa Garcia", "email": "lisa.garcia@qualix.com", "role": "qa_engineer"},
        {"name": "James Miller", "email": "james.miller@qualix.com", "role": "qa_engineer"},
        {"name": "Anna Rodriguez", "email": "anna.rodriguez@qualix.com", "role": "viewer"},
        {"name": "Robert Taylor", "email": "robert.taylor@qualix.com", "role": "viewer"},
        {"name": "Jennifer Lee", "email": "jennifer.lee@qualix.com", "role": "project_manager"},
        {"name": "Christopher Anderson", "email": "chris.anderson@qualix.com", "role": "qa_engineer"},
        {"name": "Michelle Thomas", "email": "michelle.thomas@qualix.com", "role": "tenant_admin"},
        {"name": "Kevin Martinez", "email": "kevin.martinez@qualix.com", "role": "qa_engineer"},
        {"name": "Amanda White", "email": "amanda.white@qualix.com", "role": "viewer"},
        {"name": "Daniel Harris", "email": "daniel.harris@qualix.com", "role": "project_manager"}
    ]
    
    for user_info in user_data:
        user = {
            "id": generate_uuid(),
            "name": user_info["name"],
            "email": user_info["email"],
            "role": user_info["role"],
            "tenant_id": random.choice(tenant_ids),
            "created_at": random_date_between(200, 30)
        }
        users.append(user)
    
    # Generate Requests (7 requests)
    print("🎲 Generating requests...")
    requests = []
    request_data = [
        {"name": "Alex Thompson", "email": "alex.thompson@company.com", "role": "qa_engineer", "status": "pending"},
        {"name": "Maria Gonzalez", "email": "maria.gonzalez@company.com", "role": "project_manager", "status": "approved"},
        {"name": "Tom Wilson", "email": "tom.wilson@company.com", "role": "viewer", "status": "approved"},
        {"name": "Rachel Kim", "email": "rachel.kim@company.com", "role": "tenant_admin", "status": "rejected"},
        {"name": "Steve Parker", "email": "steve.parker@company.com", "role": "qa_engineer", "status": "pending"},
        {"name": "Linda Chen", "email": "linda.chen@company.com", "role": "project_manager", "status": "approved"},
        {"name": "Mark Johnson", "email": "mark.johnson@company.com", "role": "viewer", "status": "pending"}
    ]
    
    for req_info in request_data:
        request = {
            "id": generate_uuid(),
            "name": req_info["name"],
            "email": req_info["email"],
            "requested_role": req_info["role"],
            "reason": f"Requesting {req_info['role']} access for project collaboration and testing activities.",
            "status": req_info["status"],
            "tenant_id": random.choice(tenant_ids),
            "created_at": random_date_between(60, 1)
        }
        requests.append(request)
    
    # Generate Sprint Mappings
    print("🎲 Generating sprint mappings...")
    sprint_mappings = []
    for project in projects:
        sprints_per_project = random.randint(4, 8)
        for i in range(sprints_per_project):
            start_date = datetime.utcnow() - timedelta(days=random.randint(30, 300))
            end_date = start_date + timedelta(days=14)
            
            sprint = {
                "id": generate_uuid(),
                "project_id": project["id"],
                "name": f"Sprint {i+1} - {project['name']}",
                "start_date": start_date.isoformat() + 'Z',
                "end_date": end_date.isoformat() + 'Z',
                "tenant_id": project["tenant_id"],
                "created_at": (start_date - timedelta(days=7)).isoformat() + 'Z'
            }
            sprint_mappings.append(sprint)
    
    # Generate Releases
    print("🎲 Generating releases...")
    releases = []
    for project in projects:
        releases_per_project = random.randint(3, 6)
        for i in range(releases_per_project):
            release_date = datetime.utcnow() - timedelta(days=random.randint(10, 200))
            
            release = {
                "id": generate_uuid(),
                "project_id": project["id"],
                "version_name": f"v{i+1}.{random.randint(0, 3)}.0 - {project['name']}",
                "release_date": release_date.isoformat() + 'Z',
                "tenant_id": project["tenant_id"],
                "created_at": (release_date - timedelta(days=30)).isoformat() + 'Z'
            }
            releases.append(release)
    
    print()
    print("📊 Data generation summary:")
    # Generate Users (5 users with different statuses)
    print("👥 Generating users...")
    users = []
    
    dummy_users_data = [
        {
            "uid": "user-001-approved-admin",
            "email": "admin@qualix.com",
            "displayName": "Admin User",
            "role": "super_admin",
            "status": "approved",
            "createdAt": random_date_between(30, 29),
            "approvedAt": random_date_between(29, 28),
            "approvedBy": "system@qualix.com"
        },
        {
            "uid": "user-002-approved-pm",
            "email": "pm@qualix.com",
            "displayName": "Project Manager",
            "role": "project_manager",
            "status": "approved",
            "createdAt": random_date_between(25, 24),
            "approvedAt": random_date_between(24, 23),
            "approvedBy": "admin@qualix.com"
        },
        {
            "uid": "user-003-rejected",
            "email": "rejected@example.com",
            "displayName": "Rejected User",
            "role": "pending",
            "status": "rejected",
            "createdAt": random_date_between(20, 19),
            "approvedAt": None,
            "approvedBy": "admin@qualix.com",
            "rejectionReason": "Invalid company email domain"
        },
        {
            "uid": "user-004-pending-qa",
            "email": "qa.engineer@qualix.com",
            "displayName": "QA Engineer",
            "role": "pending",
            "status": "pending",
            "createdAt": random_date_between(5, 4),
            "approvedAt": None,
            "approvedBy": None
        },
        {
            "uid": "user-005-pending-viewer",
            "email": "viewer@qualix.com",
            "displayName": "Viewer User",
            "role": "pending",
            "status": "pending",
            "createdAt": random_date_between(2, 1),
            "approvedAt": None,
            "approvedBy": None
        }
    ]
    
    for user_data in dummy_users_data:
        users.append(user_data)

    print(f"   • {len(projects)} projects")
    print(f"   • {len(user_stories)} user stories")
    print(f"   • {len(test_cases)} test cases")
    print(f"   • {len(users)} users")
    print(f"   • {len(requests)} requests")
    print(f"   • {len(sprint_mappings)} sprint mappings")
    print(f"   • {len(releases)} releases")
    print()
    
    # Seed all collections
    seed_collection_batch(db, "projects", projects)
    seed_collection_batch(db, "user_stories", user_stories)
    seed_collection_batch(db, "generated_testcases", test_cases)
    
    # Seed users with uid as document ID
    print("📝 Seeding users collection...")
    users_ref = db.collection("users")
    for user in users:
        doc_ref = users_ref.document(user["uid"])  # Use uid as document ID
        doc_ref.set(user)
    
    seed_collection_batch(db, "requests", requests)
    seed_collection_batch(db, "sprint_mappings", sprint_mappings)
    seed_collection_batch(db, "releases", releases)
    
    print()
    print("🎉 Firestore seeding completed successfully!")
    print("=" * 60)
    print("🚀 Your Qualix platform is now ready for testing with realistic data!")

if __name__ == "__main__":
    main()