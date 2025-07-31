#!/usr/bin/env python3
"""
Firestore Data Seeding Script for Qualix Platform

This script populates Firestore with realistic dummy data for testing
the frontend interactions and visual components.

Usage:
    python seed_firestore_data.py
"""

import os
import sys
import uuid
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
import asyncio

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

class FirestoreSeeder:
    def __init__(self):
        initialize_firebase()
        self.db = firestore.client()
        self.tenant_ids = ["tenant-001", "tenant-002", "tenant-003"]
        
        # Data storage for cross-references
        self.projects = []
        self.user_stories = []
        self.users = []

    async def clear_collections(self):
        """Clear existing data from collections."""
        collections = [
            'projects', 'user_stories', 'generated_testcases', 
            'users', 'requests', 'sprint_mappings', 'releases'
        ]
        
        print("🧹 Clearing existing data...")
        for collection_name in collections:
            collection_ref = self.db.collection(collection_name)
            docs = collection_ref.stream()
            
            batch = self.db.batch()
            count = 0
            for doc in docs:
                batch.delete(doc.reference)
                count += 1
                if count % 500 == 0:  # Batch limit
                    batch.commit()
                    batch = self.db.batch()
            
            if count % 500 != 0:
                batch.commit()
            
            print(f"   Cleared {count} documents from {collection_name}")

    def generate_projects(self) -> List[Dict[str, Any]]:
        """Generate project data."""
        project_names = [
            "E-commerce Platform", "Mobile Banking App", "CRM System", 
            "Analytics Dashboard", "Healthcare Portal", "Learning Management System",
            "Inventory Management", "Social Media Platform", "Travel Booking System",
            "Real Estate Portal", "Food Delivery App", "Fitness Tracker",
            "Project Management Tool", "Video Streaming Service", "IoT Dashboard",
            "Financial Trading Platform", "HR Management System", "Supply Chain Manager"
        ]
        
        descriptions = [
            "A comprehensive online shopping platform with advanced features",
            "Secure mobile banking application with biometric authentication",
            "Customer relationship management system for sales teams",
            "Business intelligence dashboard with real-time analytics",
            "Digital healthcare platform for patient management",
            "Online learning platform with interactive courses",
            "Warehouse and inventory tracking system",
            "Social networking platform with multimedia sharing",
            "Complete travel booking and management solution",
            "Real estate listing and management platform",
            "On-demand food delivery mobile application",
            "Personal fitness tracking and workout planning app",
            "Collaborative project management and task tracking tool",
            "Video streaming service with content recommendation",
            "Internet of Things device monitoring dashboard",
            "Advanced financial trading and portfolio management platform",
            "Human resources management and employee portal",
            "End-to-end supply chain management system"
        ]
        
        statuses = ["active", "archived"]
        priorities = ["high", "medium", "low"]
        
        projects = []
        for i in range(18):  # Generate 18 projects
            project = {
                "id": generate_uuid(),
                "name": project_names[i],
                "description": descriptions[i],
                "status": random.choice(statuses),
                "priority": random.choice(priorities),
                "tenant_id": random.choice(self.tenant_ids),
                "team_size": random.randint(3, 15),
                "created_at": random_date_between(365, 30)
            }
            projects.append(project)
        
        self.projects = projects
        return projects

    def generate_user_stories(self) -> List[Dict[str, Any]]:
        """Generate user story data."""
        story_templates = [
            {
                "title": "User Authentication and Login",
                "summary": "Secure user login functionality",
                "description": "As a user, I want to securely log into the system using my credentials so that I can access my personal dashboard and account information."
            },
            {
                "title": "Password Reset Functionality",
                "summary": "Self-service password reset",
                "description": "As a user, I want to reset my password when I forget it so that I can regain access to my account without contacting support."
            },
            {
                "title": "User Profile Management",
                "summary": "Update personal information",
                "description": "As a user, I want to update my profile information so that my account details remain current and accurate."
            },
            {
                "title": "Shopping Cart Management",
                "summary": "Add and manage cart items",
                "description": "As a customer, I want to add items to my shopping cart and modify quantities so that I can manage my purchases before checkout."
            },
            {
                "title": "Payment Processing",
                "summary": "Secure payment handling",
                "description": "As a customer, I want to securely pay for my orders using various payment methods so that I can complete my purchases."
            },
            {
                "title": "Order History Tracking",
                "summary": "View past orders",
                "description": "As a customer, I want to view my order history so that I can track my purchases and reorder items."
            },
            {
                "title": "Product Search and Filtering",
                "summary": "Find products easily",
                "description": "As a customer, I want to search and filter products so that I can quickly find items I'm interested in purchasing."
            },
            {
                "title": "Inventory Management",
                "summary": "Track product stock",
                "description": "As a store manager, I want to track inventory levels so that I can ensure products are available for customers."
            },
            {
                "title": "Customer Support Chat",
                "summary": "Real-time customer assistance",
                "description": "As a customer, I want to chat with support representatives so that I can get help with my questions and issues."
            },
            {
                "title": "Analytics Dashboard",
                "summary": "Business performance metrics",
                "description": "As a business owner, I want to view analytics and reports so that I can make informed decisions about my business."
            },
            {
                "title": "Mobile App Notifications",
                "summary": "Push notification system",
                "description": "As a user, I want to receive notifications about important updates so that I stay informed about relevant activities."
            },
            {
                "title": "Data Export Functionality",
                "summary": "Export data to external formats",
                "description": "As a user, I want to export my data in various formats so that I can use it in other applications or for backup purposes."
            },
            {
                "title": "Multi-language Support",
                "summary": "Internationalization features",
                "description": "As a user, I want to use the application in my preferred language so that I can better understand and navigate the interface."
            },
            {
                "title": "Advanced Search Filters",
                "summary": "Detailed search capabilities",
                "description": "As a user, I want to use advanced search filters so that I can find specific information quickly and efficiently."
            },
            {
                "title": "Automated Backup System",
                "summary": "Data protection and recovery",
                "description": "As a system administrator, I want automated backups so that data is protected and can be recovered in case of system failures."
            }
        ]
        
        statuses = ["done", "in_progress", "todo"]
        sprints = ["Sprint 1", "Sprint 2", "Sprint 3", "Sprint 4", "Sprint 5", "Sprint 6"]
        releases = ["v1.0", "v1.1", "v1.2", "v2.0", "v2.1", "v3.0"]
        
        user_stories = []
        story_counter = 1
        
        # Generate 15+ stories per project
        for project in self.projects:
            stories_per_project = random.randint(15, 20)
            
            for i in range(stories_per_project):
                template = random.choice(story_templates)
                
                story = {
                    "id": f"US-{story_counter:04d}",
                    "project_id": project["id"],
                    "title": f"{template['title']} - {project['name']}",
                    "summary": template["summary"],
                    "description": template["description"],
                    "status": random.choice(statuses),
                    "sprint": random.choice(sprints),
                    "release": random.choice(releases),
                    "cleaned": random.choice([True, False]),
                    "priority": random.choice(["low", "medium", "high", "critical"]),
                    "tenant_id": project["tenant_id"],
                    "created_at": random_date_between(180, 1)
                }
                user_stories.append(story)
                story_counter += 1
        
        self.user_stories = user_stories
        return user_stories

    def generate_test_cases(self) -> List[Dict[str, Any]]:
        """Generate test case data."""
        test_case_templates = [
            {
                "title": "Valid Login Test",
                "steps": [
                    "Navigate to login page",
                    "Enter valid username and password",
                    "Click login button",
                    "Verify successful login"
                ],
                "expected_result": "User should be successfully logged in and redirected to dashboard"
            },
            {
                "title": "Invalid Login Test",
                "steps": [
                    "Navigate to login page",
                    "Enter invalid credentials",
                    "Click login button",
                    "Verify error message is displayed"
                ],
                "expected_result": "Error message should be displayed indicating invalid credentials"
            },
            {
                "title": "Password Reset Test",
                "steps": [
                    "Click forgot password link",
                    "Enter registered email address",
                    "Submit password reset request",
                    "Check email for reset link"
                ],
                "expected_result": "Password reset email should be sent to the user"
            },
            {
                "title": "Form Validation Test",
                "steps": [
                    "Navigate to form page",
                    "Leave required fields empty",
                    "Submit form",
                    "Verify validation messages"
                ],
                "expected_result": "Validation messages should be displayed for required fields"
            },
            {
                "title": "Data Persistence Test",
                "steps": [
                    "Enter data in form fields",
                    "Save the form",
                    "Navigate away and return",
                    "Verify data is still present"
                ],
                "expected_result": "Data should be persisted and displayed correctly"
            },
            {
                "title": "Search Functionality Test",
                "steps": [
                    "Navigate to search page",
                    "Enter search criteria",
                    "Execute search",
                    "Verify results are relevant"
                ],
                "expected_result": "Search results should match the entered criteria"
            },
            {
                "title": "Mobile Responsiveness Test",
                "steps": [
                    "Open application on mobile device",
                    "Navigate through different pages",
                    "Test touch interactions",
                    "Verify layout adaptation"
                ],
                "expected_result": "Application should be fully functional and properly displayed on mobile"
            },
            {
                "title": "Performance Load Test",
                "steps": [
                    "Generate high volume of concurrent users",
                    "Execute typical user workflows",
                    "Monitor response times",
                    "Check for system stability"
                ],
                "expected_result": "System should handle load without significant performance degradation"
            }
        ]
        
        statuses = ["valid", "invalid"]
        test_cases = []
        test_counter = 1
        
        # Generate 10-20 test cases per user story
        for story in self.user_stories:
            test_cases_per_story = random.randint(10, 20)
            
            for i in range(test_cases_per_story):
                template = random.choice(test_case_templates)
                
                test_case = {
                    "id": f"TC-{test_counter:05d}",
                    "user_story_id": story["id"],
                    "project_id": story["project_id"],
                    "title": f"{template['title']} - {story['title'][:30]}...",
                    "steps": template["steps"],
                    "expected_result": template["expected_result"],
                    "status": random.choice(statuses),
                    "approved": random.choice([True, False]),
                    "tenant_id": story["tenant_id"],
                    "created_at": random_date_between(90, 1)
                }
                test_cases.append(test_case)
                test_counter += 1
        
        return test_cases

    def generate_users(self) -> List[Dict[str, Any]]:
        """Generate user data."""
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
        
        users = []
        for i, user_info in enumerate(user_data):
            user = {
                "id": generate_uuid(),
                "name": user_info["name"],
                "email": user_info["email"],
                "role": user_info["role"],
                "tenant_id": random.choice(self.tenant_ids),
                "created_at": random_date_between(200, 30)
            }
            users.append(user)
        
        self.users = users
        return users

    def generate_requests(self) -> List[Dict[str, Any]]:
        """Generate request data."""
        request_data = [
            {
                "name": "Alex Thompson",
                "email": "alex.thompson@company.com",
                "requested_role": "qa_engineer",
                "reason": "I have 3 years of QA experience and would like to contribute to test case creation and validation.",
                "status": "pending"
            },
            {
                "name": "Maria Gonzalez",
                "email": "maria.gonzalez@company.com",
                "requested_role": "project_manager",
                "reason": "I have been leading QA projects for 5 years and want to manage test case approval workflows.",
                "status": "approved"
            },
            {
                "name": "Tom Wilson",
                "email": "tom.wilson@company.com",
                "requested_role": "viewer",
                "reason": "I need read-only access to review test cases for compliance purposes.",
                "status": "approved"
            },
            {
                "name": "Rachel Kim",
                "email": "rachel.kim@company.com",
                "requested_role": "tenant_admin",
                "reason": "I need administrative access to manage users and organizational settings.",
                "status": "rejected"
            },
            {
                "name": "Steve Parker",
                "email": "steve.parker@company.com",
                "requested_role": "qa_engineer",
                "reason": "New team member joining the QA department, need access to create and manage test cases.",
                "status": "pending"
            },
            {
                "name": "Linda Chen",
                "email": "linda.chen@company.com",
                "requested_role": "project_manager",
                "reason": "Promoted to project manager role, need access to approve test cases and manage projects.",
                "status": "approved"
            },
            {
                "name": "Mark Johnson",
                "email": "mark.johnson@company.com",
                "requested_role": "viewer",
                "reason": "External auditor requiring read-only access to review testing processes.",
                "status": "pending"
            }
        ]
        
        requests = []
        for i, req_info in enumerate(request_data):
            request = {
                "id": generate_uuid(),
                "name": req_info["name"],
                "email": req_info["email"],
                "requested_role": req_info["requested_role"],
                "reason": req_info["reason"],
                "status": req_info["status"],
                "tenant_id": random.choice(self.tenant_ids),
                "created_at": random_date_between(60, 1)
            }
            requests.append(request)
        
        return requests

    def generate_sprint_mappings(self) -> List[Dict[str, Any]]:
        """Generate sprint mapping data."""
        sprint_names = [
            "Sprint 1 - Foundation", "Sprint 2 - Core Features", "Sprint 3 - User Interface",
            "Sprint 4 - Integration", "Sprint 5 - Testing", "Sprint 6 - Performance",
            "Sprint 7 - Security", "Sprint 8 - Mobile", "Sprint 9 - Analytics",
            "Sprint 10 - Deployment", "Sprint 11 - Optimization", "Sprint 12 - Maintenance"
        ]
        
        sprint_mappings = []
        
        for project in self.projects:
            # Generate 4-8 sprints per project
            sprints_per_project = random.randint(4, 8)
            
            for i in range(sprints_per_project):
                start_date = datetime.utcnow() - timedelta(days=random.randint(30, 300))
                end_date = start_date + timedelta(days=14)  # 2-week sprints
                
                sprint = {
                    "id": generate_uuid(),
                    "project_id": project["id"],
                    "name": random.choice(sprint_names),
                    "start_date": start_date.isoformat() + 'Z',
                    "end_date": end_date.isoformat() + 'Z',
                    "tenant_id": project["tenant_id"],
                    "created_at": (start_date - timedelta(days=7)).isoformat() + 'Z'
                }
                sprint_mappings.append(sprint)
        
        return sprint_mappings

    def generate_releases(self) -> List[Dict[str, Any]]:
        """Generate release data."""
        version_names = [
            "v1.0.0 - Initial Release", "v1.1.0 - Bug Fixes", "v1.2.0 - Feature Update",
            "v2.0.0 - Major Overhaul", "v2.1.0 - Performance Improvements", "v2.2.0 - Security Update",
            "v3.0.0 - Next Generation", "v3.1.0 - Mobile Optimization", "v3.2.0 - Analytics Enhancement"
        ]
        
        releases = []
        
        for project in self.projects:
            # Generate 3-6 releases per project
            releases_per_project = random.randint(3, 6)
            
            for i in range(releases_per_project):
                release_date = datetime.utcnow() - timedelta(days=random.randint(10, 200))
                
                release = {
                    "id": generate_uuid(),
                    "project_id": project["id"],
                    "version_name": random.choice(version_names),
                    "release_date": release_date.isoformat() + 'Z',
                    "tenant_id": project["tenant_id"],
                    "created_at": (release_date - timedelta(days=30)).isoformat() + 'Z'
                }
                releases.append(release)
        
        return releases

    async def seed_collection(self, collection_name: str, documents: List[Dict[str, Any]]):
        """Seed a Firestore collection with documents."""
        print(f"📝 Seeding {collection_name} collection with {len(documents)} documents...")
        
        collection_ref = self.db.collection(collection_name)
        batch = self.db.batch()
        
        for i, doc_data in enumerate(documents):
            doc_ref = collection_ref.document(doc_data["id"])
            batch.set(doc_ref, doc_data)
            
            # Commit batch every 500 documents (Firestore limit)
            if (i + 1) % 500 == 0:
                batch.commit()
                batch = self.db.batch()
                print(f"   Committed batch of 500 documents...")
        
        # Commit remaining documents
        if len(documents) % 500 != 0:
            batch.commit()
        
        print(f"✅ Successfully seeded {len(documents)} documents in {collection_name}")

    async def seed_all_data(self):
        """Seed all collections with dummy data."""
        print("🌱 Starting Firestore data seeding process...")
        print("=" * 60)
        
        # Clear existing data
        await self.clear_collections()
        print()
        
        # Generate all data
        print("🎲 Generating dummy data...")
        projects = self.generate_projects()
        user_stories = self.generate_user_stories()
        test_cases = self.generate_test_cases()
        users = self.generate_users()
        requests = self.generate_requests()
        sprint_mappings = self.generate_sprint_mappings()
        releases = self.generate_releases()
        
        print(f"   Generated {len(projects)} projects")
        print(f"   Generated {len(user_stories)} user stories")
        print(f"   Generated {len(test_cases)} test cases")
        print(f"   Generated {len(users)} users")
        print(f"   Generated {len(requests)} requests")
        print(f"   Generated {len(sprint_mappings)} sprint mappings")
        print(f"   Generated {len(releases)} releases")
        print()
        
        # Seed collections
        await self.seed_collection("projects", projects)
        await self.seed_collection("user_stories", user_stories)
        await self.seed_collection("generated_testcases", test_cases)
        await self.seed_collection("users", users)
        await self.seed_collection("requests", requests)
        await self.seed_collection("sprint_mappings", sprint_mappings)
        await self.seed_collection("releases", releases)
        
        print()
        print("🎉 Firestore seeding completed successfully!")
        print("=" * 60)
        print("📊 Summary:")
        print(f"   • {len(projects)} projects across {len(self.tenant_ids)} tenants")
        print(f"   • {len(user_stories)} user stories (avg {len(user_stories)//len(projects)} per project)")
        print(f"   • {len(test_cases)} test cases (avg {len(test_cases)//len(user_stories)} per story)")
        print(f"   • {len(users)} users with various roles")
        print(f"   • {len(requests)} access requests")
        print(f"   • {len(sprint_mappings)} sprint mappings")
        print(f"   • {len(releases)} releases")
        print()
        print("🚀 Your Qualix platform is now ready for testing!")

async def main():
    """Main function to run the seeding process."""
    seeder = FirestoreSeeder()
    await seeder.seed_all_data()

if __name__ == "__main__":
    asyncio.run(main())