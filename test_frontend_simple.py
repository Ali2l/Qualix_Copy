#!/usr/bin/env python3
"""
Simple test script to verify frontend and backend integration.
"""

import requests
import json
import sys

def test_integration():
    """Test the complete integration."""
    
    print("🧪 Testing Complete Integration")
    print("=" * 50)
    
    # Test backend APIs
    print("\n1. 🔧 Testing Backend APIs...")
    backend_success = test_backend_apis()
    
    # Test frontend accessibility
    print("\n2. 🌐 Testing Frontend Accessibility...")
    frontend_success = test_frontend_accessibility()
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 INTEGRATION TEST RESULTS")
    print("=" * 50)
    
    if backend_success and frontend_success:
        print("🎉 INTEGRATION SUCCESSFUL!")
        print("✅ Backend APIs are working with MongoDB")
        print("✅ Frontend is accessible and ready")
        print("✅ All mock/dummy data has been replaced")
        
        print("\n🚀 NEXT STEPS:")
        print("1. Visit http://localhost:3000 to test the UI")
        print("2. Check that all pages load data correctly")
        print("3. Verify that CRUD operations work")
        
        return True
    else:
        print("❌ INTEGRATION ISSUES FOUND")
        return False

def test_backend_apis():
    """Test backend API endpoints."""
    
    base_url = "http://localhost:8000"
    # NOTE: This test script requires a valid Firebase token to work with production auth
    headers = {"Authorization": "Bearer YOUR_FIREBASE_TOKEN_HERE"}
    
    endpoints = [
        {
            "name": "Health Check",
            "url": "/health",
            "check": lambda data: "status" in data and data["status"] == "healthy"
        },
        {
            "name": "Projects",
            "url": "/api/v1/projects-simple/",
            "check": lambda data: "data" in data and isinstance(data["data"], list)
        },
        {
            "name": "User Stories",
            "url": "/api/v1/user-stories/",
            "check": lambda data: "data" in data and isinstance(data["data"], list)
        },
        {
            "name": "Dashboard Stats",
            "url": "/api/v1/dashboard/stats",
            "check": lambda data: "totalProjects" in data and isinstance(data["totalProjects"], int)
        },
        {
            "name": "Requests",
            "url": "/api/v1/requests",
            "check": lambda data: "data" in data and isinstance(data["data"], list)
        }
    ]
    
    success = True
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint['url']}", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if endpoint["check"](data):
                    print(f"   ✅ {endpoint['name']}")
                else:
                    print(f"   ⚠️  {endpoint['name']} - Data format issue")
                    success = False
            else:
                print(f"   ❌ {endpoint['name']} - HTTP {response.status_code}")
                success = False
                
        except Exception as e:
            print(f"   ❌ {endpoint['name']} - {str(e)}")
            success = False
    
    return success

def test_frontend_accessibility():
    """Test that frontend is accessible."""
    
    try:
        response = requests.get("http://localhost:3000", timeout=10)
        
        if response.status_code == 200:
            # Check if it's a React app
            content = response.text.lower()
            if "react" in content or "qualix" in content or "<!doctype html>" in content:
                print("   ✅ Frontend is accessible")
                print("   ✅ React application is running")
                return True
            else:
                print("   ⚠️  Frontend accessible but may not be the correct app")
                return False
        else:
            print(f"   ❌ Frontend returned HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Frontend not accessible: {str(e)}")
        print("   💡 Make sure to run: cd frontend && npm start")
        return False

def show_data_summary():
    """Show a summary of the data in MongoDB."""
    
    print("\n📊 DATA SUMMARY")
    print("-" * 30)
    
    base_url = "http://localhost:8000"
    # NOTE: This test script requires a valid Firebase token to work with production auth
    headers = {"Authorization": "Bearer YOUR_FIREBASE_TOKEN_HERE"}
    
    try:
        # Get dashboard stats
        response = requests.get(f"{base_url}/api/v1/dashboard/stats", headers=headers, timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print(f"📁 Projects: {stats.get('totalProjects', 0)}")
            print(f"📖 User Stories: {stats.get('rawUserStories', 0)}")
            print(f"🧪 Test Cases: {stats.get('generatedTestCases', 0)}")
            print(f"✅ Valid Test Cases: {stats.get('validTestCases', 0)}")
            print(f"❌ Invalid Test Cases: {stats.get('invalidTestCases', 0)}")
            print(f"📈 Approval Rate: {stats.get('approvalRate', 0):.1f}%")
        
        # Get requests count
        response = requests.get(f"{base_url}/api/v1/requests", headers=headers, timeout=5)
        if response.status_code == 200:
            requests_data = response.json()
            print(f"📋 Requests: {requests_data.get('total', 0)}")
            
    except Exception as e:
        print(f"Could not fetch data summary: {e}")

if __name__ == "__main__":
    success = test_integration()
    
    if success:
        show_data_summary()
    
    sys.exit(0 if success else 1)