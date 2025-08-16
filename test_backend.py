#!/usr/bin/env python3
"""
Simple script to test backend endpoints (tenant-aware).

Usage:
  TENANT_SLUG=demo BASE_URL=http://localhost:8000 python3 test_backend.py
"""

import os
import requests
import json

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
TENANT_SLUG = os.getenv("TENANT_SLUG", "demo")
HEADERS = {"X-Tenant-Slug": TENANT_SLUG}

def test_dashboard_metrics():
    """Test dashboard metrics endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/dashboard/metrics", headers=HEADERS)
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
        response = requests.get(f"{BASE_URL}/api/v1/projects-simple/", headers=HEADERS)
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
        response = requests.get(f"{BASE_URL}/api/v1/user-stories/", headers=HEADERS)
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
        response = requests.get(f"{BASE_URL}/api/v1/test-cases/", headers=HEADERS)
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
        response = requests.get(f"{BASE_URL}/api/v1/requests", headers=HEADERS)
        print(f"Requests status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Requests count: {len(data.get('data', []))}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Requests error: {e}")


def test_mongo_connection():
    """Test tenant MongoDB connection and list collections"""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/test/mongo-connection", headers=HEADERS)
        print(f"Mongo connection status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"DB: {data.get('database')} collections: {data.get('collections')}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Mongo connection error: {e}")

if __name__ == "__main__":
    print("Testing backend endpoints...")
    print(f"BASE_URL={BASE_URL} TENANT_SLUG={TENANT_SLUG}")
    test_mongo_connection()
    test_dashboard_metrics()
    test_projects()
    test_user_stories()
    test_test_cases()
    test_requests()
    print("Done!")