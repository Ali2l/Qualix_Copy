#!/usr/bin/env python3
"""Test user stories API directly without middleware"""

import asyncio
import sys
import os
sys.path.append('/Users/alialkhowaiter/KiroProjects/Qualix/backend')

from motor.motor_asyncio import AsyncIOMotorClient
from app.services.mongodb_data_service import MongoDBDataService
from fastapi import Request
from unittest.mock import Mock

async def test_direct():
    """Test the data service directly with proper database connection."""
    
    # Create a proper database connection
    client = AsyncIOMotorClient('mongodb://localhost:27017/')
    db = client.superadmin_qualix
    
    print("🔍 Testing data service with direct DB connection...")
    
    # Create mock request that returns our DB directly
    request = Mock(spec=Request)
    request.state = Mock()
    request.state.tenant_info = {"slug": "superadmin", "db_name": "superadmin_qualix"}
    
    # Create service and patch the _get_db_from_request method
    service = MongoDBDataService()
    
    async def mock_get_db(req):
        return db
    
    service._get_db_from_request = mock_get_db
    
    try:
        print("\n1. Testing without project filter...")
        stories = await service.get_user_stories(request=request, limit=25)
        print(f"✅ Found {len(stories)} total stories")
        
        for i, story in enumerate(stories[:3]):
            print(f"   {i+1}. {story.get('title', 'No title')[:50]}...")
            print(f"      Type: {story.get('issue_type')}, Source: {story.get('source')}")
            print(f"      Project: {story.get('project_id', story.get('project_key'))}")
        
        print(f"\n2. Testing with project filter (ObjectId: 68acefafe9e2674603635421)...")
        filtered_stories = await service.get_user_stories(
            request=request, 
            project_id="68acefafe9e2674603635421", 
            limit=25
        )
        print(f"✅ Found {len(filtered_stories)} filtered stories")
        
        for i, story in enumerate(filtered_stories[:3]):
            print(f"   {i+1}. {story.get('title', 'No title')[:50]}...")
            print(f"      Type: {story.get('issue_type')}, Source: {story.get('source')}")
            print(f"      Project: {story.get('project_id', story.get('project_key'))}")
            
        print(f"\n3. Testing with JIRA identifier directly...")
        jira_stories = await service.get_user_stories(
            request=request, 
            project_id="SCRUM",  # Use JIRA key directly
            limit=25
        )
        print(f"✅ Found {len(jira_stories)} JIRA stories")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    await client.close()

if __name__ == "__main__":
    asyncio.run(test_direct())
