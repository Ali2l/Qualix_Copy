#!/usr/bin/env python3
"""Debug user stories API endpoint"""

import asyncio
import sys
import os
sys.path.append('/Users/alialkhowaiter/KiroProjects/Qualix/backend')

from app.services.mongodb_data_service import MongoDBDataService
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Request
from unittest.mock import Mock

async def debug_user_stories():
    """Debug the user stories method step by step."""
    
    # Create mock request with tenant info
    request = Mock(spec=Request)
    request.state = Mock()
    request.state.tenant_info = {"slug": "superadmin", "db_name": "superadmin_qualix"}
    
    # Initialize service
    service = MongoDBDataService()
    
    try:
        print("🔍 Testing get_user_stories method...")
        
        # Test without project filter first
        print("\n1. Testing without project filter...")
        stories = await service.get_user_stories(request=request, limit=5)
        print(f"✅ Success! Found {len(stories)} stories")
        
        if stories:
            for story in stories[:2]:
                print(f"   - {story.get('title', 'No title')} (type: {story.get('issue_type')}, source: {story.get('source')})")
        
        # Test with project filter
        print("\n2. Testing with project filter...")
        stories_filtered = await service.get_user_stories(
            request=request, 
            project_id="68acefafe9e2674603635421", 
            limit=5
        )
        print(f"✅ Success! Found {len(stories_filtered)} filtered stories")
        
        if stories_filtered:
            for story in stories_filtered[:2]:
                print(f"   - {story.get('title', 'No title')} (type: {story.get('issue_type')}, source: {story.get('source')})")
        
        print("\n3. Testing direct database access...")
        
        # Direct database test
        client = AsyncIOMotorClient('mongodb://localhost:27017/')
        db = client.superadmin_qualix
        
        # Test each collection
        epic_count = await db.epics.count_documents({})
        issue_count = await db.raw_all_issues.count_documents({})
        legacy_count = await db.user_stories.count_documents({})
        
        print(f"   - Epics: {epic_count}")
        print(f"   - Raw issues: {issue_count}")
        print(f"   - Legacy stories: {legacy_count}")
        
        # Test project lookup
        from bson import ObjectId
        project = await db.projects.find_one({"_id": ObjectId("68acefafe9e2674603635421")})
        if project:
            print(f"   - Project found: {project.get('jira_key')} (jira_id: {project.get('jira_id')})")
        else:
            print("   - Project not found!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_user_stories())
