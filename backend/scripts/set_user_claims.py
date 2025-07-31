#!/usr/bin/env python3
"""
Script to set custom claims for Firebase users.
This script allows you to assign roles and tenant IDs to users.
"""

import os
import sys
import asyncio
from typing import Optional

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


async def set_user_claims(email: str, role: str, tenant_id: str = "tenant-001"):
    """
    Set custom claims for a user by email.
    
    Args:
        email: User's email address
        role: User role (viewer, qa_engineer, project_manager, tenant_admin, super_admin)
        tenant_id: Tenant ID (default: tenant-001)
    """
    try:
        # Initialize Firebase Admin if not already done
        initialize_firebase()
        
        # Get user by email
        user = auth.get_user_by_email(email)
        print(f"Found user: {user.email} (UID: {user.uid})")
        
        # Set custom claims
        custom_claims = {
            "role": role,
            "tenant_id": tenant_id
        }
        
        auth.set_custom_user_claims(user.uid, custom_claims)
        print(f"✅ Successfully set custom claims for {email}:")
        print(f"   Role: {role}")
        print(f"   Tenant ID: {tenant_id}")
        
        # Verify the claims were set
        updated_user = auth.get_user(user.uid)
        if updated_user.custom_claims:
            print(f"✅ Verified custom claims: {updated_user.custom_claims}")
        else:
            print("⚠️  Warning: Custom claims not found after setting")
            
    except auth.UserNotFoundError:
        print(f"❌ Error: User with email '{email}' not found in Firebase Auth")
        print("   Make sure the user exists in Firebase Console first")
    except Exception as e:
        print(f"❌ Error setting custom claims: {str(e)}")


async def get_user_claims(email: str):
    """
    Get current custom claims for a user by email.
    
    Args:
        email: User's email address
    """
    try:
        # Initialize Firebase Admin if not already done
        initialize_firebase()
        
        # Get user by email
        user = auth.get_user_by_email(email)
        print(f"User: {user.email} (UID: {user.uid})")
        
        if user.custom_claims:
            print(f"Custom Claims: {user.custom_claims}")
        else:
            print("No custom claims set for this user")
            
    except auth.UserNotFoundError:
        print(f"❌ Error: User with email '{email}' not found in Firebase Auth")
    except Exception as e:
        print(f"❌ Error getting user claims: {str(e)}")


async def list_all_users():
    """List all users and their custom claims."""
    try:
        # Initialize Firebase Admin if not already done
        initialize_firebase()
        
        print("📋 All Firebase Users:")
        print("-" * 80)
        
        # List all users
        page = auth.list_users()
        while page:
            for user in page.users:
                print(f"Email: {user.email or 'No email'}")
                print(f"UID: {user.uid}")
                print(f"Claims: {user.custom_claims or 'None'}")
                print(f"Created: {user.user_metadata.creation_timestamp}")
                print("-" * 40)
            
            # Get next page
            page = page.get_next_page() if page.has_next_page else None
            
    except Exception as e:
        print(f"❌ Error listing users: {str(e)}")


def print_usage():
    """Print usage instructions."""
    print("""
🔧 Firebase User Claims Management Script

Usage:
    python set_user_claims.py set <email> <role> [tenant_id]
    python set_user_claims.py get <email>
    python set_user_claims.py list

Commands:
    set     Set custom claims for a user
    get     Get current custom claims for a user
    list    List all users and their claims

Roles:
    - viewer: Read-only access
    - qa_engineer: Can create user stories
    - project_manager: Can manage projects and approve test cases
    - tenant_admin: Organization-level management
    - super_admin: Platform-wide access

Examples:
    # Set super admin role
    python set_user_claims.py set superadmin@qualix.com super_admin

    # Set project manager role with specific tenant
    python set_user_claims.py set manager@company.com project_manager tenant-002

    # Get user's current claims
    python set_user_claims.py get superadmin@qualix.com

    # List all users
    python set_user_claims.py list
""")


async def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    if command == "set":
        if len(sys.argv) < 4:
            print("❌ Error: Missing required arguments for 'set' command")
            print("Usage: python set_user_claims.py set <email> <role> [tenant_id]")
            return
        
        email = sys.argv[2]
        role = sys.argv[3]
        tenant_id = sys.argv[4] if len(sys.argv) > 4 else "tenant-001"
        
        # Validate role
        valid_roles = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
        if role not in valid_roles:
            print(f"❌ Error: Invalid role '{role}'")
            print(f"Valid roles: {', '.join(valid_roles)}")
            return
        
        await set_user_claims(email, role, tenant_id)
        
    elif command == "get":
        if len(sys.argv) < 3:
            print("❌ Error: Missing email argument for 'get' command")
            print("Usage: python set_user_claims.py get <email>")
            return
        
        email = sys.argv[2]
        await get_user_claims(email)
        
    elif command == "list":
        await list_all_users()
        
    else:
        print(f"❌ Error: Unknown command '{command}'")
        print_usage()


if __name__ == "__main__":
    asyncio.run(main())