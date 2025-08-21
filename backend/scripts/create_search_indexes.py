#!/usr/bin/env python3
"""
Create MongoDB text search indexes for global search functionality.
This script creates compound text indexes on multiple collections to enable
fast full-text search across user stories, test cases, tenants, and users.
"""

import asyncio
import os
import sys
from typing import List, Dict, Any

# Add the backend app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.database.mongodb import get_tenant_db_manager
from app.config import settings


async def create_search_indexes():
    """Create text search indexes for all collections that need global search."""
    
    db_manager = get_tenant_db_manager()
    
    # Get list of all tenant databases
    master_db = db_manager.get_master_db()
    tenants_collection = master_db.tenants
    
    tenants = await tenants_collection.find({}, {"slug": 1, "database_name": 1}).to_list(None)
    
    print(f"Found {len(tenants)} tenants. Creating search indexes...")
    
    for tenant in tenants:
        tenant_slug = tenant.get("slug")
        print(f"\n=== Processing tenant: {tenant_slug} ===")
        
        try:
            tenant_db = await db_manager.get_tenant_db(tenant_slug)
            
            # User Stories Collection - Text index on title, description, acceptance_criteria
            user_stories_collection = tenant_db.user_stories
            try:
                await user_stories_collection.create_index([
                    ("title", "text"),
                    ("description", "text"), 
                    ("acceptance_criteria", "text"),
                    ("tags", "text")
                ], name="user_stories_text_search")
                print("✓ Created user_stories text index")
            except Exception as e:
                if "already exists" in str(e):
                    print("✓ user_stories text index already exists")
                else:
                    print(f"✗ Error creating user_stories index: {e}")
            
            # Test Cases Collection - Text index on title, description, steps, expected_result
            test_cases_collection = tenant_db.test_cases
            try:
                await test_cases_collection.create_index([
                    ("title", "text"),
                    ("description", "text"),
                    ("steps", "text"),
                    ("expected_result", "text"),
                    ("tags", "text")
                ], name="test_cases_text_search")
                print("✓ Created test_cases text index")
            except Exception as e:
                if "already exists" in str(e):
                    print("✓ test_cases text index already exists")
                else:
                    print(f"✗ Error creating test_cases index: {e}")
            
            # Generated Test Cases Collection - Text index on title, description, steps
            generated_test_cases_collection = tenant_db.generated_test_cases
            try:
                await generated_test_cases_collection.create_index([
                    ("title", "text"),
                    ("description", "text"),
                    ("steps", "text"),
                    ("expected_result", "text")
                ], name="generated_test_cases_text_search")
                print("✓ Created generated_test_cases text index")
            except Exception as e:
                if "already exists" in str(e):
                    print("✓ generated_test_cases text index already exists")
                else:
                    print(f"✗ Error creating generated_test_cases index: {e}")
            
            # Users Collection - Text index on display_name, email
            users_collection = tenant_db.users
            try:
                await users_collection.create_index([
                    ("display_name", "text"),
                    ("email", "text"),
                    ("first_name", "text"),
                    ("last_name", "text")
                ], name="users_text_search")
                print("✓ Created users text index")
            except Exception as e:
                if "already exists" in str(e):
                    print("✓ users text index already exists")
                else:
                    print(f"✗ Error creating users index: {e}")
            
            # Projects Collection - Text index on name, description
            projects_collection = tenant_db.projects
            try:
                await projects_collection.create_index([
                    ("name", "text"),
                    ("description", "text")
                ], name="projects_text_search")
                print("✓ Created projects text index")
            except Exception as e:
                if "already exists" in str(e):
                    print("✓ projects text index already exists")
                else:
                    print(f"✗ Error creating projects index: {e}")
                    
        except Exception as e:
            print(f"✗ Error processing tenant {tenant_slug}: {e}")
    
    # Create text index on master tenants collection
    print(f"\n=== Processing master database ===")
    try:
        await tenants_collection.create_index([
            ("name", "text"),
            ("slug", "text"),
            ("domain", "text")
        ], name="tenants_text_search")
        print("✓ Created tenants text index")
    except Exception as e:
        if "already exists" in str(e):
            print("✓ tenants text index already exists")
        else:
            print(f"✗ Error creating tenants index: {e}")
    
    print(f"\n=== Search indexes creation completed ===")


async def list_search_indexes():
    """List all text search indexes for verification."""
    
    db_manager = get_tenant_db_manager()
    master_db = db_manager.get_master_db()
    tenants_collection = master_db.tenants
    
    tenants = await tenants_collection.find({}, {"slug": 1}).to_list(None)
    
    print(f"=== Search Indexes Summary ===")
    
    for tenant in tenants:
        tenant_slug = tenant.get("slug")
        print(f"\nTenant: {tenant_slug}")
        
        try:
            tenant_db = await db_manager.get_tenant_db(tenant_slug)
            
            collections = ["user_stories", "test_cases", "generated_test_cases", "users", "projects"]
            
            for collection_name in collections:
                collection = tenant_db[collection_name]
                indexes = await collection.list_indexes().to_list(None)
                text_indexes = [idx for idx in indexes if idx.get("key", {}).get("_fts") == "text"]
                if text_indexes:
                    print(f"  ✓ {collection_name}: {len(text_indexes)} text index(es)")
                else:
                    print(f"  ✗ {collection_name}: No text indexes")
                    
        except Exception as e:
            print(f"  ✗ Error checking {tenant_slug}: {e}")
    
    # Check master database
    print(f"\nMaster Database:")
    indexes = await tenants_collection.list_indexes().to_list(None)
    text_indexes = [idx for idx in indexes if idx.get("key", {}).get("_fts") == "text"]
    if text_indexes:
        print(f"  ✓ tenants: {len(text_indexes)} text index(es)")
    else:
        print(f"  ✗ tenants: No text indexes")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Manage MongoDB search indexes")
    parser.add_argument("--list", action="store_true", help="List existing search indexes")
    parser.add_argument("--create", action="store_true", help="Create search indexes")
    
    args = parser.parse_args()
    
    if args.list:
        asyncio.run(list_search_indexes())
    elif args.create:
        asyncio.run(create_search_indexes())
    else:
        print("Please specify --create or --list")
        parser.print_help()
