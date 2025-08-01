#!/usr/bin/env python3
"""
Sample data seeding script for MongoDB.

This creates sample data directly in MongoDB for testing the migration.

Usage:
    python seed_mongodb_sample.py
"""

import os
import sys
import uuid
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def connect_mongodb():
    """Connect to MongoDB."""
    try:
        host = os.getenv("MONGODB_HOST", "localhost")
        port = os.getenv("MONGODB_PORT", "27017")
        database_name = os.getenv("MONGODB_DATABASE", "qualix")
        
        connection_string = f"mongodb://{host}:{port}"
        client = MongoClient(connection_string)
        
        # Test connection
        client.admin.command('ping')
        print(f"✅ Connected to MongoDB at {connection_string}")
        
        return client[database_name]
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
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

def clear_collections(db):
    """Clear all collections."""
    collections = [
        'projects', 'user_stories', 'generated_testcases', 
        'users', 'requests', 'sprint_mappings', 'releases'
    ]
    
    for collection_name in collections:
        result = db[collection_name].delete_many({})
        print(f"🧹 Cleared {result.deleted_count} documents from {collection_name}")

def create_indexes(db):
    """Create indexes for optimal performance."""
    print("🔧 Creating MongoDB indexes...")
    
    try:
        # Projects collection indexes
        db.projects.create_index([("tenant_id", 1)])
        db.projects.create_index([("tenant_id", 1), ("status", 1)])
        db.projects.create_index([("created_at", -1)])
        
        # User stories collection indexes
        db.user_stories.create_index([("tenant_id", 1)])
        db.user_stories.create_index([("tenant_id", 1), ("project_id", 1)])
        db.user_stories.create_index([("tenant_id", 1), ("status", 1)])
        db.user_stories.create_index([("created_at", -1)])
        
        # Test cases collection indexes
        db.generated_testcases.create_index([("tenant_id", 1)])
        db.generated_testcases.create_index([("tenant_id", 1), ("user_story_id", 1)])
        db.generated_testcases.create_index([("tenant_id", 1), ("project_id", 1)])
        db.generated_testcases.create_index([("tenant_id", 1), ("status", 1)])
        db.generated_testcases.create_index([("created_at", -1)])
        
        # Users collection indexes (linked to Firebase Auth)
        db.users.create_index([("uid", 1)], unique=True)
        db.users.create_index([("email", 1)])
        db.users.create_index([("status", 1)])
        
        # Requests collection indexes
        db.requests.create_index([("tenant_id", 1)])
        db.requests.create_index([("status", 1)])
        db.requests.create_index([("created_at", -1)])
        
        # Sprint mappings collection indexes
        db.sprint_mappings.create_index([("tenant_id", 1)])
        db.sprint_mappings.create_index([("tenant_id", 1), ("project_id", 1)])
        
        print("   ✅ Indexes created successfully")
        
    except Exception as e:
        print(f"   ⚠️ Some indexes failed to create: {e}")

def seed_sample_data(db):
    """Seed sample data into MongoDB."""
    print("🌱 Seeding sample data...")
    
    # Tenant IDs for multi-tenancy
    tenant_ids = ["tenant-001", "tenant-002", "tenant-003"]
    
    # Generate Projects
    projects = []
    project_names = [
        "E-commerce Platform", "Mobile Banking App", "CRM System", 
        "Analytics Dashboard", "Healthcare Portal", "Learning Management System"
    ]
    
    for i, name in enumerate(project_names):
        project_id = generate_uuid()
        project = {
            "_id": project_id,
            "name": name,
            "description": f"A comprehensive {name.lower()} with advanced features",
            "status": random.choice(["active", "archived"]),
            "priority": random.choice(["high", "medium", "low"]),
            "tenant_id": random.choice(tenant_ids),
            "team_size": random.randint(3, 15),
            "created_at": random_date_between(365, 30)
        }
        projects.append(project)
    
    # Insert projects
    if projects:
        db.projects.insert_many(projects)
        print(f"   ✅ Created {len(projects)} projects")
    
    # Generate User Stories
    user_stories = []
    story_templates = [
        "User Authentication and Login",
        "Password Reset Functionality", 
        "User Profile Management",
        "Data Export and Import",
        "Search and Filter Features"
    ]
    
    story_counter = 1
    for project in projects:
        stories_per_project = random.randint(5, 10)
        for i in range(stories_per_project):
            template = random.choice(story_templates)
            story_id = f"US-{story_counter:04d}"
            story = {
                "_id": story_id,
                "project_id": project["_id"],
                "title": f"{template} - {project['name']}",
                "summary": f"Implement {template.lower()} for the {project['name'].lower()}",
                "description": f"As a user, I want {template.lower()} so that I can effectively use the system.",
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
    
    # Insert user stories
    if user_stories:
        db.user_stories.insert_many(user_stories)
        print(f"   ✅ Created {len(user_stories)} user stories")
    
    # Generate Test Cases
    test_cases = []
    test_counter = 1
    
    for story in user_stories:
        test_cases_per_story = random.randint(3, 8)
        for i in range(test_cases_per_story):
            test_case_id = f"TC-{test_counter:05d}"
            test_case = {
                "_id": test_case_id,
                "user_story_id": story["_id"],
                "project_id": story["project_id"],
                "title": f"Test case for {story['title'][:40]}...",
                "steps": [
                    "Navigate to the relevant page",
                    "Perform the required action",
                    "Verify the expected behavior",
                    "Check for any error conditions"
                ],
                "expected_result": f"The system should behave as specified in {story['_id']}",
                "status": random.choice(["valid", "invalid"]),
                "approved": random.choice([True, False]),
                "tenant_id": story["tenant_id"],
                "created_at": random_date_between(90, 1)
            }
            test_cases.append(test_case)
            test_counter += 1
    
    # Insert test cases
    if test_cases:
        db.generated_testcases.insert_many(test_cases)
        print(f"   ✅ Created {len(test_cases)} test cases")
    
    # Generate Users (linked to Firebase Auth)
    users = [
        {
            "_id": "user-001-approved-admin",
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
            "_id": "user-002-approved-pm",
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
            "_id": "user-003-pending-qa",
            "uid": "user-003-pending-qa",
            "email": "qa.engineer@qualix.com",
            "displayName": "QA Engineer",
            "role": "pending",
            "status": "pending",
            "createdAt": random_date_between(5, 4),
            "approvedAt": None,
            "approvedBy": None
        }
    ]
    
    # Insert users
    if users:
        db.users.insert_many(users)
        print(f"   ✅ Created {len(users)} users")
    
    # Generate Requests
    requests = [
        {
            "_id": generate_uuid(),
            "name": "Alex Thompson",
            "email": "alex.thompson@company.com",
            "requested_role": "qa_engineer",
            "reason": "Requesting QA engineer access for project collaboration.",
            "status": "pending",
            "tenant_id": random.choice(tenant_ids),
            "created_at": random_date_between(60, 1)
        },
        {
            "_id": generate_uuid(),
            "name": "Maria Gonzalez",
            "email": "maria.gonzalez@company.com",
            "requested_role": "project_manager",
            "reason": "Requesting project manager access for team leadership.",
            "status": "approved",
            "tenant_id": random.choice(tenant_ids),
            "created_at": random_date_between(45, 1)
        }
    ]
    
    # Insert requests
    if requests:
        db.requests.insert_many(requests)
        print(f"   ✅ Created {len(requests)} requests")
    
    # Generate Sprint Mappings
    sprint_mappings = []
    for project in projects:
        sprints_per_project = random.randint(2, 4)
        for i in range(sprints_per_project):
            start_date = datetime.utcnow() - timedelta(days=random.randint(30, 300))
            end_date = start_date + timedelta(days=14)
            
            sprint = {
                "_id": generate_uuid(),
                "project_id": project["_id"],
                "name": f"Sprint {i+1} - {project['name']}",
                "start_date": start_date.isoformat() + 'Z',
                "end_date": end_date.isoformat() + 'Z',
                "tenant_id": project["tenant_id"],
                "created_at": (start_date - timedelta(days=7)).isoformat() + 'Z'
            }
            sprint_mappings.append(sprint)
    
    # Insert sprint mappings
    if sprint_mappings:
        db.sprint_mappings.insert_many(sprint_mappings)
        print(f"   ✅ Created {len(sprint_mappings)} sprint mappings")

def main():
    """Main seeding function."""
    print("🚀 Starting MongoDB sample data seeding...")
    print("=" * 60)
    
    # Connect to MongoDB
    db = connect_mongodb()
    
    # Clear existing data
    clear_collections(db)
    
    # Create indexes
    create_indexes(db)
    
    # Seed sample data
    seed_sample_data(db)
    
    print("\n" + "=" * 60)
    print("🎉 MongoDB sample data seeding completed successfully!")
    print("✅ Sample data is ready for testing the MongoDB migration")
    print("🔐 Firebase Authentication integration maintained")
    print("=" * 60)

if __name__ == "__main__":
    main()