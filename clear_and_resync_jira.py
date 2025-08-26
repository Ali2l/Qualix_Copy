#!/usr/bin/env python3
"""
Script to clear existing JIRA data and re-sync with fixed description format.
"""

import asyncio
import httpx
import json

# Configuration
BASE_URL = "http://localhost:8000"
TEST_HEADERS = {
    "Content-Type": "application/json",
    "X-Tenant-Slug": "superadmin",  # Your tenant slug
    "Authorization": "Bearer YOUR_TOKEN_HERE"  # Replace with actual token
}

async def clear_jira_collections():
    """Clear existing JIRA collections to remove complex descriptions."""
    
    print("🧹 Clearing existing JIRA data...")
    
    # You can run these MongoDB commands in MongoDB Compass or CLI:
    collections_to_clear = [
        "epics",
        "raw_all_issues", 
        "projects"  # Only JIRA-synced projects with sync_source: "jira"
    ]
    
    print("Run these commands in MongoDB Compass for superadmin_qualix database:")
    print("\n# Clear JIRA-synced data:")
    for collection in collections_to_clear:
        if collection == "projects":
            print(f'db.{collection}.deleteMany({{"sync_source": "jira"}})')
        else:
            print(f'db.{collection}.deleteMany({{}})')
    
    print("\n# Or run in MongoDB CLI:")
    print("use superadmin_qualix")
    for collection in collections_to_clear:
        if collection == "projects":
            print(f'db.{collection}.deleteMany({{"sync_source": "jira"}})')
        else:
            print(f'db.{collection}.deleteMany({{}})')

async def trigger_resync():
    """Trigger a fresh JIRA sync with fixed description format."""
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        print("\n🔄 Triggering fresh JIRA sync...")
        
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/jira/sync/all",
                headers=TEST_HEADERS
            )
            
            print(f"Sync status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Sync result: {json.dumps(result, indent=2)}")
                
                # Check if sync was successful
                if result.get("success"):
                    print("✅ JIRA sync completed successfully!")
                    print(f"Projects: {result.get('results', {}).get('projects', {})}")
                    print(f"Issues: {result.get('results', {}).get('issues', {})}")
                else:
                    print(f"❌ Sync failed: {result.get('message')}")
            else:
                print(f"❌ Sync request failed: {response.text}")
                
        except Exception as e:
            print(f"❌ Error triggering sync: {e}")

async def verify_data():
    """Verify that data was synced with proper format."""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("\n🔍 Verifying synced data...")
        
        try:
            # Check user stories endpoint
            response = await client.get(
                f"{BASE_URL}/api/v1/user-stories?limit=5",
                headers=TEST_HEADERS
            )
            
            if response.status_code == 200:
                stories = response.json()
                print(f"Found {len(stories)} user stories")
                
                for story in stories[:2]:  # Show first 2 stories
                    print(f"\n📋 Story: {story.get('title', 'No title')}")
                    print(f"   Source: {story.get('source', 'unknown')}")
                    print(f"   Type: {story.get('issue_type', 'unknown')}")
                    desc = story.get('description', '')
                    if desc:
                        # Show first 100 chars of description
                        desc_preview = desc[:100] + "..." if len(desc) > 100 else desc
                        print(f"   Desc: {desc_preview}")
                    else:
                        print("   Desc: (empty)")
                        
            else:
                print(f"❌ Failed to get user stories: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error verifying data: {e}")

async def main():
    """Main execution function."""
    
    print("JIRA Data Clear & Re-sync Tool")
    print("=" * 40)
    
    print("\n⚠️  IMPORTANT: Update TEST_HEADERS with your actual auth token before running!")
    
    # Step 1: Clear existing data
    await clear_jira_collections()
    
    # Wait for user to clear data manually
    input("\n🛑 Please run the MongoDB commands above to clear existing data, then press Enter to continue...")
    
    # Step 2: Trigger re-sync
    await trigger_resync()
    
    # Step 3: Verify results
    await verify_data()
    
    print("\n✅ Complete! Check your frontend to see if user stories now appear.")

if __name__ == "__main__":
    asyncio.run(main())
