#!/usr/bin/env python3
"""
Test script to verify JIRA configuration persistence across save/load operations.
This tests the tenant context consistency fix.
"""

import asyncio
import httpx
import json
from typing import Dict, Any

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_TENANT_SLUG = "tenant-001"  # Adjust based on your test tenant
TEST_HEADERS = {
    "Content-Type": "application/json",
    "X-Tenant-Slug": TEST_TENANT_SLUG,  # For local testing
    "Authorization": "Bearer YOUR_TEST_TOKEN_HERE"  # Replace with actual token
}

# Test JIRA config data
TEST_JIRA_CONFIG = {
    "base_url": "https://test-company.atlassian.net",
    "email": "test@example.com",
    "api_token": "test-api-token-12345"
}

async def test_jira_config_persistence():
    """Test complete JIRA config save/load cycle."""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("🔧 Testing JIRA Configuration Persistence")
        print("=" * 50)
        
        # Step 1: Test connection (optional)
        print("\n1️⃣ Testing JIRA connection...")
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/jira/config/test",
                json=TEST_JIRA_CONFIG,
                headers=TEST_HEADERS
            )
            print(f"   Connection test status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"   Connection result: {result.get('message', 'Success')}")
        except Exception as e:
            print(f"   Connection test failed: {e}")
            print("   ⚠️  Continuing with save/load test...")
        
        # Step 2: Save JIRA configuration
        print("\n2️⃣ Saving JIRA configuration...")
        try:
            response = await client.post(
                f"{BASE_URL}/api/v1/jira/config/save",
                json=TEST_JIRA_CONFIG,
                headers=TEST_HEADERS
            )
            print(f"   Save status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   Save result: {result.get('message', 'Unknown')}")
                save_success = result.get('success', False)
                print(f"   Save success: {save_success}")
            else:
                print(f"   Save failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"   Save failed with exception: {e}")
            return False
        
        # Step 3: Load JIRA configuration
        print("\n3️⃣ Loading JIRA configuration...")
        try:
            response = await client.get(
                f"{BASE_URL}/api/v1/jira/config",
                headers=TEST_HEADERS
            )
            print(f"   Load status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   Load result: {result.get('message', 'Unknown')}")
                load_success = result.get('success', False)
                print(f"   Load success: {load_success}")
                
                config_data = result.get('config', {})
                print(f"   Config found: {bool(config_data)}")
                
                if config_data:
                    print(f"   Base URL: {config_data.get('base_url', 'NOT_FOUND')}")
                    print(f"   Email: {config_data.get('email', 'NOT_FOUND')}")
                    print(f"   API Token: {'***masked***' if config_data.get('api_token') else 'NOT_FOUND'}")
                    
                    # Verify data integrity
                    if (config_data.get('base_url') == TEST_JIRA_CONFIG['base_url'] and 
                        config_data.get('email') == TEST_JIRA_CONFIG['email'] and
                        config_data.get('api_token') == TEST_JIRA_CONFIG['api_token']):
                        print("   ✅ Data integrity verified!")
                        return True
                    else:
                        print("   ❌ Data integrity check failed!")
                        print(f"      Expected: {TEST_JIRA_CONFIG}")
                        print(f"      Got: {config_data}")
                        return False
                else:
                    print("   ❌ No configuration data returned!")
                    return False
            else:
                print(f"   Load failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"   Load failed with exception: {e}")
            return False

async def main():
    """Main test function."""
    print("JIRA Configuration Persistence Test")
    print("Please ensure your backend is running on http://localhost:8000")
    print("and update TEST_HEADERS with a valid auth token before running.\n")
    
    success = await test_jira_config_persistence()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 JIRA Configuration Persistence Test PASSED!")
        print("   Save/Load cycle works correctly with tenant context.")
    else:
        print("❌ JIRA Configuration Persistence Test FAILED!")
        print("   There are still issues with the save/load cycle.")
    
    return success

if __name__ == "__main__":
    result = asyncio.run(main())
    exit(0 if result else 1)
