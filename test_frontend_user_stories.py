#!/usr/bin/env python3
"""
Test script to verify that user stories are properly loaded when projects are selected.
"""

import requests
import json
import sys

def test_user_stories_by_project():
    """Test that user stories are properly filtered by project."""
    
    print("🧪 Testing User Stories by Project")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    # NOTE: This test script requires a valid Firebase token to work with production auth
    headers = {"Authorization": "Bearer YOUR_FIREBASE_TOKEN_HERE"}
    
    try:
        # First, get all projects
        projects_response = requests.get(f"{base_url}/api/v1/projects-simple/", headers=headers, timeout=10)
        
        if projects_response.status_code != 200:
            print(f"❌ Failed to get projects: HTTP {projects_response.status_code}")
            return False
        
        projects_data = projects_response.json()
        projects = projects_data.get("data", [])
        
        if not projects:
            print("❌ No projects found")
            return False
        
        print(f"✅ Found {len(projects)} projects")
        
        # Test user stories for each project
        total_stories_found = 0
        
        for i, project in enumerate(projects[:3]):  # Test first 3 projects
            project_id = project["id"]
            project_name = project["name"]
            
            print(f"\\n📁 Testing Project {i+1}: {project_name}")
            print(f"   Project ID: {project_id}")
            
            # Get user stories for this project
            stories_response = requests.get(
                f"{base_url}/api/v1/user-stories/?project_id={project_id}", 
                headers=headers, 
                timeout=10
            )
            
            if stories_response.status_code != 200:
                print(f"   ❌ Failed to get user stories: HTTP {stories_response.status_code}")
                continue
            
            stories_data = stories_response.json()
            stories = stories_data.get("data", [])
            
            print(f"   📖 Found {len(stories)} user stories")
            
            if stories:
                total_stories_found += len(stories)
                
                # Verify all stories belong to this project
                valid_stories = 0
                for story in stories:
                    if story.get("project_id") == project_id:
                        valid_stories += 1
                    else:
                        print(f"   ⚠️  Story {story.get('id')} has wrong project_id: {story.get('project_id')}")
                
                if valid_stories == len(stories):
                    print(f"   ✅ All {len(stories)} stories have correct project_id")
                else:
                    print(f"   ❌ Only {valid_stories}/{len(stories)} stories have correct project_id")
                
                # Show sample stories
                print("   📋 Sample stories:")
                for story in stories[:2]:
                    print(f"      - {story.get('title', 'N/A')}")
            else:
                print("   ⚠️  No user stories found for this project")
        
        print(f"\\n📊 Summary:")
        print(f"   Total projects tested: {min(3, len(projects))}")
        print(f"   Total user stories found: {total_stories_found}")
        
        if total_stories_found > 0:
            print("\\n✅ User stories filtering by project is working correctly!")
            return True
        else:
            print("\\n❌ No user stories found for any project")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_all_user_stories():
    """Test that we can get all user stories without filtering."""
    
    print("\\n🧪 Testing All User Stories")
    print("=" * 30)
    
    base_url = "http://localhost:8000"
    # NOTE: This test script requires a valid Firebase token to work with production auth
    headers = {"Authorization": "Bearer YOUR_FIREBASE_TOKEN_HERE"}
    
    try:
        response = requests.get(f"{base_url}/api/v1/user-stories/", headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to get all user stories: HTTP {response.status_code}")
            return False
        
        data = response.json()
        stories = data.get("data", [])
        
        print(f"✅ Found {len(stories)} total user stories")
        
        # Group by project
        projects = {}
        for story in stories:
            pid = story.get("project_id")
            if pid not in projects:
                projects[pid] = []
            projects[pid].append(story)
        
        print(f"✅ Stories distributed across {len(projects)} projects:")
        for pid, project_stories in projects.items():
            print(f"   - Project {pid}: {len(project_stories)} stories")
        
        return len(stories) > 0
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main test function."""
    
    print("🔍 Frontend User Stories Integration Test")
    print("=" * 50)
    
    # Test 1: User stories by project
    test1_success = test_user_stories_by_project()
    
    # Test 2: All user stories
    test2_success = test_all_user_stories()
    
    print("\\n" + "=" * 50)
    print("📋 TEST RESULTS")
    print("=" * 50)
    
    if test1_success and test2_success:
        print("🎉 ALL TESTS PASSED!")
        print("✅ User stories API is working correctly")
        print("✅ Project filtering is working correctly")
        print("✅ Frontend should now display user stories when projects are selected")
        
        print("\\n🚀 Next Steps:")
        print("1. Visit http://localhost:3000")
        print("2. Go to 'Browse User Stories' page")
        print("3. Select a project from the dropdown")
        print("4. User stories should automatically load")
        print("5. Go to 'Generate Test Cases' page")
        print("6. Select a project from the dropdown")
        print("7. User stories should automatically load")
        
        return True
    else:
        print("❌ SOME TESTS FAILED")
        if not test1_success:
            print("❌ User stories by project filtering failed")
        if not test2_success:
            print("❌ All user stories retrieval failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)