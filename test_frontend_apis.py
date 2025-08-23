#!/usr/bin/env python3
"""
Test script to verify all frontend API endpoints work correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"
# NOTE: This test script requires a valid Firebase token to work with production auth
HEADERS = {"Authorization": "Bearer YOUR_FIREBASE_TOKEN_HERE"}

def test_dashboard_data():
    """Test dashboard data loading"""
    print("\n=== Testing Dashboard Data ===")
    
    # Test dashboard metrics
    response = requests.get(f"{BASE_URL}/api/v1/dashboard/metrics", headers=HEADERS)
    print(f"Dashboard metrics: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Stats: {data.get('stats', {})}")
        print(f"  Charts: {list(data.get('charts', {}).keys())}")
    else:
        print(f"  Error: {response.text}")
    
    # Test dashboard releases
    response = requests.get(f"{BASE_URL}/api/v1/dashboard/releases", headers=HEADERS)
    print(f"Dashboard releases: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Releases: {data.get('releases', [])}")

def test_projects_data():
    """Test projects data loading"""
    print("\n=== Testing Projects Data ===")
    
    response = requests.get(f"{BASE_URL}/api/v1/projects-simple/", headers=HEADERS)
    print(f"Projects list: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        projects = data.get('data', [])
        print(f"  Projects count: {len(projects)}")
        if projects:
            print(f"  Sample project: {projects[0].get('name', 'N/A')}")
    else:
        print(f"  Error: {response.text}")

def test_user_stories_data():
    """Test user stories data loading"""
    print("\n=== Testing User Stories Data ===")
    
    response = requests.get(f"{BASE_URL}/api/v1/user-stories/", headers=HEADERS)
    print(f"User stories list: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        stories = data.get('data', [])
        print(f"  User stories count: {len(stories)}")
        if stories:
            print(f"  Sample story: {stories[0].get('title', 'N/A')}")
            print(f"  Sample status: {stories[0].get('status', 'N/A')}")
    else:
        print(f"  Error: {response.text}")

def test_test_cases_data():
    """Test test cases data loading"""
    print("\n=== Testing Test Cases Data ===")
    
    response = requests.get(f"{BASE_URL}/api/v1/test-cases/", headers=HEADERS)
    print(f"Test cases list: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        test_cases = data.get('data', {}).get('testCases', [])
        print(f"  Test cases count: {len(test_cases)}")
        if test_cases:
            print(f"  Sample test case: {test_cases[0].get('title', 'N/A')}")
    else:
        print(f"  Error: {response.text}")

def test_requests_data():
    """Test requests data loading"""
    print("\n=== Testing Requests Data ===")
    
    # Test requests list
    response = requests.get(f"{BASE_URL}/api/v1/requests", headers=HEADERS)
    print(f"Requests list: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        requests_list = data.get('data', [])
        print(f"  Requests count: {len(requests_list)}")
    else:
        print(f"  Error: {response.text}")
    
    # Test requests counts
    response = requests.get(f"{BASE_URL}/api/v1/requests/counts", headers=HEADERS)
    print(f"Requests counts: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Counts: {data}")
    
    # Test pending users
    response = requests.get(f"{BASE_URL}/api/v1/users/pending", headers=HEADERS)
    print(f"Pending users: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        users = data.get('data', [])
        print(f"  Pending users count: {len(users)}")

def test_ai_generation():
    """Test AI test case generation"""
    print("\n=== Testing AI Generation ===")
    
    # First get a user story ID
    response = requests.get(f"{BASE_URL}/api/v1/user-stories/", headers=HEADERS)
    if response.status_code == 200:
        stories = response.json().get('data', [])
        if stories:
            story_id = stories[0]['id']
            
            # Test AI generation
            payload = {
                "user_story_id": story_id,
                "project_id": stories[0].get('project_id')
            }
            response = requests.post(f"{BASE_URL}/api/v1/ai/generate-testcases", 
                                   json=payload, headers=HEADERS)
            print(f"AI generation: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success', False)}")
                print(f"  Generated count: {data.get('generated_count', 0)}")
            else:
                print(f"  Error: {response.text}")
        else:
            print("  No user stories available for testing")
    else:
        print("  Could not get user stories for testing")

if __name__ == "__main__":
    print("Testing all frontend API endpoints...")
    test_dashboard_data()
    test_projects_data()
    test_user_stories_data()
    test_test_cases_data()
    test_requests_data()
    test_ai_generation()
    print("\n=== Test Complete ===")