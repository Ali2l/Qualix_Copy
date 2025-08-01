#!/usr/bin/env python3
"""
Simple script to test backend endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_dashboard_metrics():
    """Test dashboard metrics endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/dashboard/metrics")
        print(f"Dashboard metrics status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Stats: {data.get('stats', {})}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Dashboard metrics error: {e}")

def test_projects():
    """Test projects endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/projects-simple/")
        print(f"Projects status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Projects count: {len(data.get('data', []))}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Projects error: {e}")

def test_user_stories():
    """Test user stories endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/user-stories/")
        print(f"User stories status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"User stories count: {len(data.get('data', []))}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"User stories error: {e}")

def test_test_cases():
    """Test test cases endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/test-cases/")
        print(f"Test cases status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Test cases count: {len(data.get('data', {}).get('testCases', []))}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Test cases error: {e}")

def test_requests():
    """Test requests endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/requests")
        print(f"Requests status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Requests count: {len(data.get('data', []))}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Requests error: {e}")

if __name__ == "__main__":
    print("Testing backend endpoints...")
    test_dashboard_metrics()
    test_projects()
    test_user_stories()
    test_test_cases()
    test_requests()
    print("Done!")