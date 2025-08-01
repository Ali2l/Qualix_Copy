#!/usr/bin/env python3
"""
Script to set up the super admin user properly.
This ensures both Firebase Auth and Firestore profile exist.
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

def setup_superadmin():
    """Set up the super admin user with both Firebase Auth and Firestore profile."""
    initialize_firebase()
    
    # Super admin details
    email = "superadmin@qualix.com"
    password = "adminadmin"
    display_name = "Super Administrator"
    role = "super_admin"
    tenant_id = "tenant-001"
    
    try:
        # Check if user exists in Firebase Auth
        try:
            user = auth.get_user_by_email(email)
            print(f"✅ User exists in Firebase Auth: {user.email} (UID: {user.uid})")
            user_uid = user.uid
        except auth.UserNotFoundError:
            # Create user in Firebase Auth
            print(f"🔧 Creating user in Firebase Auth...")
            user = auth.create_user(
                email=email,
                password=password,
                display_name=display_name,
                email_verified=True
            )
            print(f"✅ Created user in Firebase Auth: {user.email} (UID: {user.uid})")
            user_uid = user.uid
        
        # Set custom claims
        custom_claims = {
            "role": role,
            "tenant_id": tenant_id
        }
        auth.set_custom_user_claims(user_uid, custom_claims)
        print(f"✅ Set custom claims: {custom_claims}")
        
        # Create/update user profile in Firestore
        db = firestore.client()
        user_profile = {
            "uid": user_uid,
            "email": email,
            "displayName": display_name,
            "role": role,
            "status": "approved",
            "tenant_id": tenant_id,
            "createdAt": datetime.utcnow().isoformat() + 'Z',
            "approvedAt": datetime.utcnow().isoformat() + 'Z',
            "approvedBy": "system",
            "updatedAt": datetime.utcnow().isoformat() + 'Z'
        }
        
        # Use UID as document ID
        db.collection('users').document(user_uid).set(user_profile)
        print(f"✅ Created/updated user profile in Firestore")
        
        print(f"\n🎉 Super admin setup complete!")
        print(f"📧 Email: {email}")
        print(f"🔑 Password: {password}")
        print(f"👤 Role: {role}")
        print(f"🏢 Tenant: {tenant_id}")
        print(f"\n🌐 You can now login at: http://localhost:3000")
        
    except Exception as e:
        print(f"❌ Error setting up super admin: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    setup_superadmin()