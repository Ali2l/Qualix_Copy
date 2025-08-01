#!/usr/bin/env python3
"""
Migration script to move data from Firestore to MongoDB.

This script preserves Firebase Authentication while migrating all data
collections to MongoDB localhost:27017.

Usage:
    python migrate_firestore_to_mongodb.py
"""

import os
import sys
import asyncio
from datetime import datetime
from typing import Dict, List, Any

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import firebase_admin
from firebase_admin import firestore, credentials
from pymongo import MongoClient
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
        
        # Try the service account file in the app/firebase directory
        if not service_account_path:
            service_account_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), 
                "app", "firebase", "qualix-app-54546-firebase-adminsdk-fbsvc-1282f2c395.json"
            )
        
        if service_account_path and os.path.exists(service_account_path):
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred)
            print(f"✅ Firebase initialized with service account (project: {project_id})")
        else:
            cred = credentials.ApplicationDefault()
            firebase_admin.initialize_app(cred)
            print(f"✅ Firebase initialized with default credentials")
            
    except Exception as e:
        print(f"❌ Firebase initialization failed: {e}")
        sys.exit(1)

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

def migrate_collection(firestore_db, mongodb_db, collection_name: str) -> int:
    """Migrate a single collection from Firestore to MongoDB."""
    print(f"🔄 Migrating {collection_name}...")
    
    try:
        # Get all documents from Firestore
        firestore_collection = firestore_db.collection(collection_name)
        docs = list(firestore_collection.stream())
        
        if not docs:
            print(f"   No documents found in {collection_name}")
            return 0
        
        # Prepare documents for MongoDB
        mongodb_docs = []
        for doc in docs:
            doc_data = doc.to_dict()
            
            # Use Firestore document ID as MongoDB _id
            doc_data['_id'] = doc.id
            
            # Handle special cases for users collection
            if collection_name == 'users':
                # Keep uid as the primary identifier for Firebase Auth linking
                if 'uid' not in doc_data:
                    doc_data['uid'] = doc.id
            
            mongodb_docs.append(doc_data)
        
        # Clear existing MongoDB collection
        mongodb_db[collection_name].drop()
        
        # Insert documents into MongoDB
        if mongodb_docs:
            result = mongodb_db[collection_name].insert_many(mongodb_docs)
            print(f"   ✅ Migrated {len(result.inserted_ids)} documents")
            return len(result.inserted_ids)
        else:
            return 0
            
    except Exception as e:
        print(f"   ❌ Failed to migrate {collection_name}: {e}")
        return 0

def create_mongodb_indexes(mongodb_db):
    """Create indexes in MongoDB for optimal performance."""
    print("🔧 Creating MongoDB indexes...")
    
    try:
        # Projects collection indexes
        mongodb_db.projects.create_index([("tenant_id", 1)])
        mongodb_db.projects.create_index([("tenant_id", 1), ("status", 1)])
        mongodb_db.projects.create_index([("created_at", -1)])
        
        # User stories collection indexes
        mongodb_db.user_stories.create_index([("tenant_id", 1)])
        mongodb_db.user_stories.create_index([("tenant_id", 1), ("project_id", 1)])
        mongodb_db.user_stories.create_index([("tenant_id", 1), ("status", 1)])
        mongodb_db.user_stories.create_index([("created_at", -1)])
        
        # Test cases collection indexes
        mongodb_db.generated_testcases.create_index([("tenant_id", 1)])
        mongodb_db.generated_testcases.create_index([("tenant_id", 1), ("user_story_id", 1)])
        mongodb_db.generated_testcases.create_index([("tenant_id", 1), ("project_id", 1)])
        mongodb_db.generated_testcases.create_index([("tenant_id", 1), ("status", 1)])
        mongodb_db.generated_testcases.create_index([("created_at", -1)])
        
        # Users collection indexes (linked to Firebase Auth)
        mongodb_db.users.create_index([("uid", 1)], unique=True)
        mongodb_db.users.create_index([("email", 1)])
        mongodb_db.users.create_index([("status", 1)])
        
        # Requests collection indexes
        mongodb_db.requests.create_index([("tenant_id", 1)])
        mongodb_db.requests.create_index([("status", 1)])
        mongodb_db.requests.create_index([("created_at", -1)])
        
        # Sprint mappings collection indexes
        mongodb_db.sprint_mappings.create_index([("tenant_id", 1)])
        mongodb_db.sprint_mappings.create_index([("tenant_id", 1), ("project_id", 1)])
        
        print("   ✅ Indexes created successfully")
        
    except Exception as e:
        print(f"   ⚠️ Some indexes failed to create: {e}")

def verify_migration(firestore_db, mongodb_db, collections: List[str]):
    """Verify that migration was successful."""
    print("\n🔍 Verifying migration...")
    
    all_good = True
    for collection_name in collections:
        try:
            # Count documents in both databases
            firestore_count = len(list(firestore_db.collection(collection_name).stream()))
            mongodb_count = mongodb_db[collection_name].count_documents({})
            
            if firestore_count == mongodb_count:
                print(f"   ✅ {collection_name}: {mongodb_count} documents")
            else:
                print(f"   ❌ {collection_name}: Firestore({firestore_count}) != MongoDB({mongodb_count})")
                all_good = False
                
        except Exception as e:
            print(f"   ❌ {collection_name}: Verification failed - {e}")
            all_good = False
    
    return all_good

def main():
    """Main migration function."""
    print("🚀 Starting Firestore to MongoDB migration...")
    print("=" * 60)
    print("📋 Migration Plan:")
    print("   • Keep Firebase Authentication (users, tokens, custom claims)")
    print("   • Migrate data collections to MongoDB")
    print("   • Link user profiles to Firebase Auth UIDs")
    print("=" * 60)
    
    # Initialize connections
    initialize_firebase()
    firestore_db = firestore.client()
    mongodb_db = connect_mongodb()
    
    # Collections to migrate
    collections_to_migrate = [
        'projects',
        'user_stories', 
        'generated_testcases',
        'users',  # User profiles linked to Firebase Auth
        'requests',
        'sprint_mappings',
        'releases'
    ]
    
    # Perform migration
    total_migrated = 0
    migration_summary = {}
    
    for collection_name in collections_to_migrate:
        count = migrate_collection(firestore_db, mongodb_db, collection_name)
        migration_summary[collection_name] = count
        total_migrated += count
    
    # Create indexes
    create_mongodb_indexes(mongodb_db)
    
    # Verify migration
    verification_passed = verify_migration(firestore_db, mongodb_db, collections_to_migrate)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 Migration Summary:")
    for collection, count in migration_summary.items():
        print(f"   • {collection}: {count} documents")
    print(f"\n   Total migrated: {total_migrated} documents")
    
    if verification_passed:
        print("\n🎉 Migration completed successfully!")
        print("✅ All data has been migrated from Firestore to MongoDB")
        print("🔐 Firebase Authentication remains active for user management")
    else:
        print("\n⚠️ Migration completed with some issues")
        print("Please review the verification results above")
    
    print("\n🔧 Next steps:")
    print("   1. Update backend services to use MongoDB")
    print("   2. Test API endpoints with new database")
    print("   3. Update frontend services if needed")
    print("=" * 60)

if __name__ == "__main__":
    main()