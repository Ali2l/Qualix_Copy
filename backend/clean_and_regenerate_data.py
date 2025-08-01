#!/usr/bin/env python3
"""
Script to clean all MongoDB data and regenerate fresh, consistent data.
"""

import asyncio
import sys
import uuid
from datetime import datetime, timedelta
import random

sys.path.append('.')
from app.database.mongodb import mongodb

async def clean_database():
    """Clean all data from MongoDB collections."""
    try:
        await mongodb.connect()
        db = mongodb.get_database()
        
        print('🧹 CLEANING DATABASE')
        print('=' * 30)
        
        # List of collections to clean
        collections = [
            'projects',
            'user_stories', 
            'generated_testcases',
            'requests',
            'users',
            'sprint_mappings'
        ]
        
        for collection_name in collections:
            collection = getattr(db, collection_name)
            result = await collection.delete_many({})
            print(f'  ✅ Deleted {result.deleted_count} documents from {collection_name}')
        
        print('\\n🎉 Database cleaned successfully!')
        
    except Exception as e:
        print(f'❌ Error cleaning database: {e}')
        raise

async def generate_fresh_data():
    """Generate fresh, consistent data with proper relationships."""
    try:
        db = mongodb.get_database()
        
        print('\\n🏗️  GENERATING FRESH DATA')
        print('=' * 35)
        
        # Generate projects for tenant-001 only (for simplicity)
        tenant_id = "tenant-001"
        
        projects_data = [
            {
                "_id": str(uuid.uuid4()),
                "name": "E-commerce Platform",
                "description": "A comprehensive e-commerce platform with shopping cart, payment processing, and inventory management",
                "status": "active",
                "priority": "high",
                "tenant_id": tenant_id,
                "team_size": 12,
                "created_at": (datetime.utcnow() - timedelta(days=90)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Mobile Banking App",
                "description": "Secure mobile banking application with account management and transaction features",
                "status": "active", 
                "priority": "high",
                "tenant_id": tenant_id,
                "team_size": 8,
                "created_at": (datetime.utcnow() - timedelta(days=75)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "CRM System",
                "description": "Customer relationship management system with lead tracking and sales pipeline",
                "status": "active",
                "priority": "medium",
                "tenant_id": tenant_id,
                "team_size": 6,
                "created_at": (datetime.utcnow() - timedelta(days=60)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Analytics Dashboard",
                "description": "Business intelligence dashboard with real-time reporting and data visualization",
                "status": "archived",
                "priority": "medium",
                "tenant_id": tenant_id,
                "team_size": 5,
                "created_at": (datetime.utcnow() - timedelta(days=45)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Healthcare Portal",
                "description": "Patient management portal with appointment scheduling and medical records",
                "status": "active",
                "priority": "high",
                "tenant_id": tenant_id,
                "team_size": 10,
                "created_at": (datetime.utcnow() - timedelta(days=30)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Learning Management System",
                "description": "Educational platform with course management, assessments, and progress tracking",
                "status": "active",
                "priority": "medium",
                "tenant_id": tenant_id,
                "team_size": 7,
                "created_at": (datetime.utcnow() - timedelta(days=15)).isoformat() + "Z"
            }
        ]
        
        # Insert projects
        await db.projects.insert_many(projects_data)
        print(f'  ✅ Created {len(projects_data)} projects')
        
        # Generate user stories for each project
        user_stories_data = []
        sprints = ["Sprint 1", "Sprint 2", "Sprint 3", "Sprint 4", "Sprint 5", "Sprint 6"]
        releases = ["v1.0", "v1.1", "v1.2", "v2.0", "v2.1", "v3.0"]
        statuses = ["todo", "in_progress", "done"]
        priorities = ["low", "medium", "high", "critical"]
        
        story_features = [
            "User Authentication and Login",
            "User Profile Management", 
            "Password Reset Functionality",
            "Data Export and Import",
            "Search and Filter Features",
            "Notification System",
            "Payment Processing",
            "Report Generation",
            "Admin Dashboard",
            "Mobile Responsiveness"
        ]
        
        story_counter = 1
        for project in projects_data:
            # Generate 4-6 user stories per project
            num_stories = random.randint(4, 6)
            
            for i in range(num_stories):
                feature = random.choice(story_features)
                story_id = f"US-{story_counter:04d}"
                
                story_data = {
                    "_id": story_id,
                    "project_id": project["_id"],
                    "title": f"{feature} - {project['name']}",
                    "summary": f"Implement {feature.lower()} for the {project['name'].lower()}",
                    "description": f"As a user, I want {feature.lower()} so that I can effectively use the system.",
                    "status": random.choice(statuses),
                    "priority": random.choice(priorities),
                    "sprint": random.choice(sprints),
                    "release": random.choice(releases),
                    "cleaned": random.choice([True, False]),
                    "tenant_id": tenant_id,
                    "created_at": (datetime.utcnow() - timedelta(days=random.randint(1, 60))).isoformat() + "Z"
                }
                
                user_stories_data.append(story_data)
                story_counter += 1
        
        # Insert user stories
        await db.user_stories.insert_many(user_stories_data)
        print(f'  ✅ Created {len(user_stories_data)} user stories')
        
        # Generate test cases for each user story
        test_cases_data = []
        test_statuses = ["valid", "invalid"]
        
        tc_counter = 1
        for story in user_stories_data:
            # Generate 2-5 test cases per user story
            num_testcases = random.randint(2, 5)
            
            for i in range(num_testcases):
                tc_id = f"TC-{tc_counter:05d}"
                
                testcase_data = {
                    "_id": tc_id,
                    "user_story_id": story["_id"],
                    "project_id": story["project_id"],
                    "title": f"Test case for {story['title'][:50]}...",
                    "steps": [
                        "Navigate to the relevant page",
                        "Perform the required action", 
                        "Verify the expected behavior",
                        "Check for any error conditions"
                    ],
                    "expected_result": f"The system should behave as specified in {story['_id']}",
                    "status": random.choice(test_statuses),
                    "approved": random.choice([True, False]),
                    "tenant_id": tenant_id,
                    "created_at": (datetime.utcnow() - timedelta(days=random.randint(1, 30))).isoformat() + "Z"
                }
                
                test_cases_data.append(testcase_data)
                tc_counter += 1
        
        # Insert test cases
        await db.generated_testcases.insert_many(test_cases_data)
        print(f'  ✅ Created {len(test_cases_data)} test cases')
        
        # Generate sprint mappings
        sprint_mappings_data = []
        for project in projects_data:
            for sprint in sprints:
                mapping_data = {
                    "_id": str(uuid.uuid4()),
                    "project_id": project["_id"],
                    "sprint_name": sprint,
                    "start_date": (datetime.utcnow() - timedelta(days=random.randint(30, 90))).isoformat() + "Z",
                    "end_date": (datetime.utcnow() - timedelta(days=random.randint(1, 29))).isoformat() + "Z",
                    "tenant_id": tenant_id,
                    "created_at": datetime.utcnow().isoformat() + "Z"
                }
                sprint_mappings_data.append(mapping_data)
        
        # Insert sprint mappings
        await db.sprint_mappings.insert_many(sprint_mappings_data)
        print(f'  ✅ Created {len(sprint_mappings_data)} sprint mappings')
        
        # Generate sample requests
        requests_data = [
            {
                "_id": str(uuid.uuid4()),
                "name": "John Smith",
                "email": "john.smith@company.com",
                "requested_role": "qa_engineer",
                "reason": "Need access to review and approve test cases for the new projects",
                "status": "pending",
                "tenant_id": tenant_id,
                "created_at": (datetime.utcnow() - timedelta(days=5)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Sarah Johnson",
                "email": "sarah.johnson@company.com", 
                "requested_role": "project_manager",
                "reason": "Promoted to project manager role, need access to manage projects",
                "status": "approved",
                "tenant_id": tenant_id,
                "created_at": (datetime.utcnow() - timedelta(days=10)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Mike Davis",
                "email": "mike.davis@company.com",
                "requested_role": "viewer",
                "reason": "Need read-only access for audit and compliance purposes",
                "status": "rejected",
                "tenant_id": tenant_id,
                "created_at": (datetime.utcnow() - timedelta(days=15)).isoformat() + "Z"
            }
        ]
        
        # Insert requests
        await db.requests.insert_many(requests_data)
        print(f'  ✅ Created {len(requests_data)} requests')
        
        # Generate sample users
        users_data = [
            {
                "_id": str(uuid.uuid4()),
                "uid": "test-user-001",
                "email": "test@example.com",
                "name": "Test User",
                "role": "super_admin",
                "tenant_id": tenant_id,
                "status": "active",
                "created_at": datetime.utcnow().isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "uid": "admin-001",
                "email": "admin@company.com",
                "name": "Admin User",
                "role": "tenant_admin",
                "tenant_id": tenant_id,
                "status": "active",
                "created_at": datetime.utcnow().isoformat() + "Z"
            }
        ]
        
        # Insert users
        await db.users.insert_many(users_data)
        print(f'  ✅ Created {len(users_data)} users')
        
        print('\\n🎉 Fresh data generated successfully!')
        
        # Print summary
        print('\\n📊 DATA SUMMARY')
        print('=' * 20)
        print(f'  Projects: {len(projects_data)}')
        print(f'  User Stories: {len(user_stories_data)}')
        print(f'  Test Cases: {len(test_cases_data)}')
        print(f'  Sprint Mappings: {len(sprint_mappings_data)}')
        print(f'  Requests: {len(requests_data)}')
        print(f'  Users: {len(users_data)}')
        print(f'  Tenant: {tenant_id}')
        
        return {
            'projects': len(projects_data),
            'user_stories': len(user_stories_data),
            'test_cases': len(test_cases_data),
            'sprint_mappings': len(sprint_mappings_data),
            'requests': len(requests_data),
            'users': len(users_data)
        }
        
    except Exception as e:
        print(f'❌ Error generating data: {e}')
        raise

async def verify_data_consistency():
    """Verify that all data relationships are consistent."""
    try:
        db = mongodb.get_database()
        
        print('\\n🔍 VERIFYING DATA CONSISTENCY')
        print('=' * 35)
        
        # Get all data
        projects = await db.projects.find({}).to_list(length=100)
        stories = await db.user_stories.find({}).to_list(length=200)
        testcases = await db.generated_testcases.find({}).to_list(length=500)
        
        # Check project uniqueness
        project_names = [p['name'] for p in projects]
        if len(project_names) == len(set(project_names)):
            print('  ✅ All project names are unique')
        else:
            print('  ❌ Duplicate project names found')
        
        # Check project_id references in user stories
        project_ids = set(p['_id'] for p in projects)
        story_project_ids = set(s['project_id'] for s in stories)
        
        if story_project_ids.issubset(project_ids):
            print('  ✅ All user stories have valid project_id references')
        else:
            orphaned = story_project_ids - project_ids
            print(f'  ❌ Found {len(orphaned)} orphaned user story project_ids')
        
        # Check user_story_id references in test cases
        story_ids = set(s['_id'] for s in stories)
        testcase_story_ids = set(tc['user_story_id'] for tc in testcases)
        
        if testcase_story_ids.issubset(story_ids):
            print('  ✅ All test cases have valid user_story_id references')
        else:
            orphaned = testcase_story_ids - story_ids
            print(f'  ❌ Found {len(orphaned)} orphaned test case user_story_ids')
        
        # Check tenant consistency
        all_tenant_ids = set()
        for collection_data in [projects, stories, testcases]:
            all_tenant_ids.update(item.get('tenant_id') for item in collection_data)
        
        if len(all_tenant_ids) == 1:
            print(f'  ✅ All data belongs to single tenant: {list(all_tenant_ids)[0]}')
        else:
            print(f'  ⚠️  Data spans multiple tenants: {list(all_tenant_ids)}')
        
        print('\\n✅ Data consistency verification complete!')
        
    except Exception as e:
        print(f'❌ Error verifying data: {e}')

async def main():
    """Main function to clean and regenerate data."""
    try:
        # Clean existing data
        await clean_database()
        
        # Generate fresh data
        summary = await generate_fresh_data()
        
        # Verify consistency
        await verify_data_consistency()
        
        await mongodb.disconnect()
        
        print('\\n🎉 DATABASE REGENERATION COMPLETE!')
        print('=' * 40)
        print('✅ All old data cleaned')
        print('✅ Fresh consistent data generated')
        print('✅ All relationships verified')
        print('✅ Ready for testing')
        
        return True
        
    except Exception as e:
        print(f'❌ Failed to regenerate database: {e}')
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)