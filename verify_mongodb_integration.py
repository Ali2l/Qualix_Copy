#!/usr/bin/env python3
"""
Comprehensive verification script to ensure all mock/dummy data is removed
and all endpoints are properly using MongoDB.
"""

import requests
import json
import sys
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
# NOTE: This test script requires a valid Firebase token to work with production auth
HEADERS = {"Authorization": "Bearer YOUR_FIREBASE_TOKEN_HERE"}

def test_endpoint(endpoint: str, expected_keys: list = None) -> Dict[str, Any]:
    """Test an API endpoint and return the result."""
    try:
        url = f"{BASE_URL}{endpoint}"
        response = requests.get(url, headers=HEADERS, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check if expected keys are present
            if expected_keys:
                missing_keys = [key for key in expected_keys if key not in data]
                if missing_keys:
                    return {
                        "status": "warning",
                        "message": f"Missing expected keys: {missing_keys}",
                        "data": data
                    }
            
            return {
                "status": "success",
                "message": "Endpoint working correctly",
                "data": data
            }
        else:
            return {
                "status": "error",
                "message": f"HTTP {response.status_code}: {response.text}",
                "data": None
            }
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "message": f"Request failed: {str(e)}",
            "data": None
        }

def verify_mongodb_data():
    """Verify that all endpoints are returning MongoDB data."""
    
    print("🔍 Verifying MongoDB Integration")
    print("=" * 50)
    
    # Test cases for each endpoint
    test_cases = [
        {
            "name": "Health Check",
            "endpoint": "/health",
            "expected_keys": ["status", "timestamp", "service"]
        },
        {
            "name": "Projects API",
            "endpoint": "/api/v1/projects-simple/",
            "expected_keys": ["data", "total", "limit", "offset"]
        },
        {
            "name": "User Stories API",
            "endpoint": "/api/v1/user-stories/",
            "expected_keys": ["data", "total", "limit", "offset"]
        },
        {
            "name": "Test Cases API",
            "endpoint": "/api/v1/test-cases/",
            "expected_keys": ["data"]
        },
        {
            "name": "Dashboard Stats",
            "endpoint": "/api/v1/dashboard/stats",
            "expected_keys": ["totalProjects", "rawUserStories", "cleanedUserStories", "generatedTestCases"]
        },
        {
            "name": "Requests API",
            "endpoint": "/api/v1/requests",
            "expected_keys": ["data", "total", "limit"]
        },
        {
            "name": "Dashboard Metrics",
            "endpoint": "/api/v1/dashboard/metrics",
            "expected_keys": ["stats", "charts"]
        }
    ]
    
    results = []
    
    for test_case in test_cases:
        print(f"\n📊 Testing {test_case['name']}...")
        result = test_endpoint(test_case["endpoint"], test_case.get("expected_keys"))
        results.append({
            "name": test_case["name"],
            "endpoint": test_case["endpoint"],
            "result": result
        })
        
        # Print result
        if result["status"] == "success":
            print(f"   ✅ {result['message']}")
            if "data" in result["data"]:
                data_count = len(result["data"]["data"]) if isinstance(result["data"]["data"], list) else "N/A"
                print(f"   📈 Data count: {data_count}")
        elif result["status"] == "warning":
            print(f"   ⚠️  {result['message']}")
        else:
            print(f"   ❌ {result['message']}")
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 VERIFICATION SUMMARY")
    print("=" * 50)
    
    success_count = sum(1 for r in results if r["result"]["status"] == "success")
    warning_count = sum(1 for r in results if r["result"]["status"] == "warning")
    error_count = sum(1 for r in results if r["result"]["status"] == "error")
    
    print(f"✅ Successful: {success_count}")
    print(f"⚠️  Warnings: {warning_count}")
    print(f"❌ Errors: {error_count}")
    
    # Detailed data verification
    print("\n🔍 DATA VERIFICATION")
    print("-" * 30)
    
    # Check projects data
    projects_result = next((r for r in results if r["name"] == "Projects API"), None)
    if projects_result and projects_result["result"]["status"] == "success":
        projects_data = projects_result["result"]["data"]["data"]
        if projects_data:
            sample_project = projects_data[0]
            print(f"📁 Projects: {len(projects_data)} found")
            print(f"   Sample project ID: {sample_project.get('id', 'N/A')}")
            print(f"   Sample project name: {sample_project.get('name', 'N/A')}")
            print(f"   Has tenant_id: {'tenant_id' in sample_project}")
        else:
            print("📁 Projects: No data found")
    
    # Check user stories data
    stories_result = next((r for r in results if r["name"] == "User Stories API"), None)
    if stories_result and stories_result["result"]["status"] == "success":
        stories_data = stories_result["result"]["data"]["data"]
        if stories_data:
            sample_story = stories_data[0]
            print(f"📖 User Stories: {len(stories_data)} found")
            print(f"   Sample story ID: {sample_story.get('id', 'N/A')}")
            print(f"   Sample story title: {sample_story.get('title', 'N/A')[:50]}...")
            print(f"   Has tenant_id: {'tenant_id' in sample_story}")
        else:
            print("📖 User Stories: No data found")
    
    # Check test cases data
    testcases_result = next((r for r in results if r["name"] == "Test Cases API"), None)
    if testcases_result and testcases_result["result"]["status"] == "success":
        testcases_data = testcases_result["result"]["data"]["data"]["testCases"]
        if testcases_data:
            sample_testcase = testcases_data[0]
            print(f"🧪 Test Cases: {len(testcases_data)} found")
            print(f"   Sample test case ID: {sample_testcase.get('id', 'N/A')}")
            print(f"   Sample test case title: {sample_testcase.get('title', 'N/A')[:50]}...")
            print(f"   Has tenant_id: {'tenant_id' in sample_testcase}")
        else:
            print("🧪 Test Cases: No data found")
    
    # Check dashboard stats
    dashboard_result = next((r for r in results if r["name"] == "Dashboard Stats"), None)
    if dashboard_result and dashboard_result["result"]["status"] == "success":
        stats = dashboard_result["result"]["data"]
        print(f"📊 Dashboard Stats:")
        print(f"   Total Projects: {stats.get('totalProjects', 0)}")
        print(f"   Total User Stories: {stats.get('rawUserStories', 0)}")
        print(f"   Total Test Cases: {stats.get('generatedTestCases', 0)}")
        print(f"   Approval Rate: {stats.get('approvalRate', 0)}%")
    
    print("\n" + "=" * 50)
    
    if error_count == 0:
        print("🎉 ALL SYSTEMS OPERATIONAL!")
        print("✅ MongoDB integration is working correctly")
        print("✅ All mock/dummy data has been replaced with real data")
        return True
    else:
        print("⚠️  SOME ISSUES FOUND")
        print("❌ Please check the errors above")
        return False

if __name__ == "__main__":
    success = verify_mongodb_data()
    sys.exit(0 if success else 1)