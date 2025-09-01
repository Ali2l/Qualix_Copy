#!/usr/bin/env python3
"""
Script to recreate the Firestore users collection.
This creates user profiles in Firestore to match Firebase Auth users.
"""

import os
import sys
from datetime import datetime

# Add the parent directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import firebase_admin
from firebase_admin import auth, firestore, credentials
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

def recreate_users_collection():
    """Recreate the users collection in Firestore."""
    initialize_firebase()
    
    try:
        db = firestore.client()
        
        # Get all users from Firebase Auth
        print("🔍 Getting users from Firebase Auth...")
        page = auth.list_users()
        users = list(page.users)
        
        if not users:
            print("❌ No users found in Firebase Auth")
            return
        
        print(f"📋 Found {len(users)} users in Firebase Auth")
        
        # Create user profiles in Firestore
        for user in users:
            try:
                # Get custom claims
                user_record = auth.get_user(user.uid)
                custom_claims = user_record.custom_claims or {}
                
                # Create user profile
                user_profile = {
                    "uid": user.uid,
                    "email": user.email,
                    "displayName": user.display_name or user.email.split('@')[0] if user.email else 'User',
                    "role": custom_claims.get("role", "viewer"),
                    "status": "approved",
                    "tenant_id": custom_claims.get("tenant_id", "tenant-001"),
                    "createdAt": datetime.utcnow().isoformat() + 'Z',
                    "approvedAt": datetime.utcnow().isoformat() + 'Z',
                    "approvedBy": "system",
                    "updatedAt": datetime.utcnow().isoformat() + 'Z'
                }
                
                # Save to Firestore
                db.collection('users').document(user.uid).set(user_profile)
                print(f"✅ Created profile for {user.email} (role: {user_profile['role']})")
                
            except Exception as e:
                print(f"❌ Error creating profile for {user.email}: {e}")
        
        print(f"\n🎉 Users collection recreated successfully!")
        print(f"📊 Created {len(users)} user profiles in Firestore")
        
    except Exception as e:
        print(f"❌ Error recreating users collection: {str(e)}")
        
        # Check if it's a database not found error
        if "does not exist" in str(e):
            print(f"\n💡 Firestore database doesn't exist. To create it:")
            print(f"1. Go to https://console.firebase.google.com/project/qualix-app-54546/firestore")
            print(f"2. Click 'Create database'")
            print(f"3. Choose 'Start in test mode' for development")
            print(f"4. Select a location (us-central1 recommended)")
            print(f"5. Run this script again")

if __name__ == "__main__":
    recreate_users_collection()