#!/usr/bin/env python3
"""
Script to verify the super admin user has correct custom claims.
"""

import os
import sys
from datetime import datetime

# Add the parent directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import firebase_admin
from firebase_admin import auth, credentials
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

def verify_superadmin():
    """Verify the super admin user has correct custom claims."""
    initialize_firebase()
    
    email = "superadmin@qualix.com"
    
    try:
        # Get user by email
        user = auth.get_user_by_email(email)
        print(f"✅ Found user: {user.email} (UID: {user.uid})")
        
        # Get custom claims
        user_record = auth.get_user(user.uid)
        custom_claims = user_record.custom_claims or {}
        
        print(f"📋 Custom claims: {custom_claims}")
        
        # Check required claims
        required_claims = {
            'role': 'super_admin',
            'tenant_id': 'tenant-001'
        }
        
        all_good = True
        for key, expected_value in required_claims.items():
            actual_value = custom_claims.get(key)
            if actual_value == expected_value:
                print(f"✅ {key}: {actual_value}")
            else:
                print(f"❌ {key}: expected '{expected_value}', got '{actual_value}'")
                all_good = False
        
        if all_good:
            print(f"\n🎉 Super admin is properly configured!")
            print(f"📧 Email: {email}")
            print(f"🔑 Password: adminadmin")
            print(f"👤 Role: super_admin")
            print(f"🏢 Tenant: tenant-001")
        else:
            print(f"\n❌ Super admin configuration has issues!")
            
            # Try to fix the claims
            print(f"🔧 Attempting to fix custom claims...")
            auth.set_custom_user_claims(user.uid, required_claims)
            print(f"✅ Custom claims updated!")
        
    except auth.UserNotFoundError:
        print(f"❌ User not found: {email}")
        print(f"💡 Run 'python scripts/setup_superadmin.py' to create the user")
    except Exception as e:
        print(f"❌ Error verifying super admin: {str(e)}")

if __name__ == "__main__":
    verify_superadmin()