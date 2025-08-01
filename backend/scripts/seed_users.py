#!/usr/bin/env python3
"""
Seed Firestore with dummy users for testing.
Creates a 'users' collection with user profiles.
"""

import sys
import os
from datetime import datetime, timedelta
import random

# Add the parent directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.middleware.auth_middleware import initialize_firebase
from firebase_admin import firestore

def create_dummy_users():
    """Create dummy users for testing."""
    
    # Initialize Firebase
    initialize_firebase()
    db = firestore.client()
    
    # Clear existing users
    print("🧹 Clearing existing users...")
    users_ref = db.collection('users')
    docs = users_ref.stream()
    for doc in docs:
        doc.reference.delete()
    
    # Create dummy users
    dummy_users = [
        {
            "uid": "user-001-approved-admin",
            "email": "admin@qualix.com",
            "displayName": "Admin User",
            "role": "super_admin",
            "status": "approved",
            "createdAt": (datetime.utcnow() - timedelta(days=30)).isoformat() + 'Z',
            "approvedAt": (datetime.utcnow() - timedelta(days=29)).isoformat() + 'Z',
            "approvedBy": "system@qualix.com"
        },
        {
            "uid": "user-002-approved-pm",
            "email": "pm@qualix.com",
            "displayName": "Project Manager",
            "role": "project_manager",
            "status": "approved",
            "createdAt": (datetime.utcnow() - timedelta(days=25)).isoformat() + 'Z',
            "approvedAt": (datetime.utcnow() - timedelta(days=24)).isoformat() + 'Z',
            "approvedBy": "admin@qualix.com"
        },
        {
            "uid": "user-003-rejected",
            "email": "rejected@example.com",
            "displayName": "Rejected User",
            "role": "pending",
            "status": "rejected",
            "createdAt": (datetime.utcnow() - timedelta(days=20)).isoformat() + 'Z',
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
            "createdAt": (datetime.utcnow() - timedelta(days=5)).isoformat() + 'Z',
            "approvedAt": None,
            "approvedBy": None
        },
        {
            "uid": "user-005-pending-viewer",
            "email": "viewer@qualix.com",
            "displayName": "Viewer User",
            "role": "pending",
            "status": "pending",
            "createdAt": (datetime.utcnow() - timedelta(days=2)).isoformat() + 'Z',
            "approvedAt": None,
            "approvedBy": None
        }
    ]
    
    print("👥 Creating dummy users...")
    
    for user_data in dummy_users:
        # Use uid as document ID
        doc_ref = db.collection('users').document(user_data['uid'])
        doc_ref.set(user_data)
        
        status_emoji = {
            'approved': '✅',
            'rejected': '❌',
            'pending': '⏳'
        }.get(user_data['status'], '❓')
        
        print(f"   {status_emoji} {user_data['displayName']} ({user_data['email']}) - {user_data['status']}")
    
    print(f"\n✅ Successfully created {len(dummy_users)} users!")
    print("\nUser Summary:")
    print("   • 2 approved users (1 super_admin, 1 project_manager)")
    print("   • 1 rejected user")
    print("   • 2 pending users")
    
    return dummy_users

def verify_users():
    """Verify that users were created correctly."""
    db = firestore.client()
    
    print("\n🔍 Verifying users...")
    users_ref = db.collection('users')
    docs = list(users_ref.stream())
    
    status_counts = {'approved': 0, 'rejected': 0, 'pending': 0}
    
    for doc in docs:
        user_data = doc.to_dict()
        status = user_data.get('status', 'unknown')
        if status in status_counts:
            status_counts[status] += 1
        
        print(f"   📄 {doc.id}: {user_data.get('displayName')} - {status}")
    
    print(f"\nStatus Summary:")
    for status, count in status_counts.items():
        emoji = {'approved': '✅', 'rejected': '❌', 'pending': '⏳'}[status]
        print(f"   {emoji} {status.title()}: {count}")
    
    return len(docs)

if __name__ == "__main__":
    try:
        print("🚀 Starting user seeding process...")
        
        # Create users
        users = create_dummy_users()
        
        # Verify creation
        total_users = verify_users()
        
        print(f"\n🎉 User seeding completed successfully!")
        print(f"   Total users created: {total_users}")
        
    except Exception as e:
        print(f"❌ Error during user seeding: {str(e)}")
        sys.exit(1)