#!/usr/bin/env python3
"""
Script to add more projects to tenant-001 for testing.
"""

import asyncio
import sys
import uuid
from datetime import datetime, timedelta
import random

sys.path.append('.')
from app.database.mongodb import mongodb

async def add_projects():
    """Add more projects to tenant-001."""
    
    try:
        await mongodb.connect()
        db = mongodb.get_database()
        
        # New projects to add to tenant-001
        new_projects = [
            {
                "_id": str(uuid.uuid4()),
                "name": "E-commerce Platform",
                "description": "A comprehensive e-commerce platform with advanced features",
                "status": "active",
                "priority": "high",
                "tenant_id": "tenant-001",
                "team_size": 12,
                "created_at": (datetime.utcnow() - timedelta(days=30)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Healthcare Portal",
                "description": "A comprehensive healthcare portal with advanced features",
                "status": "active",
                "priority": "high",
                "tenant_id": "tenant-001",
                "team_size": 8,
                "created_at": (datetime.utcnow() - timedelta(days=45)).isoformat() + "Z"
            },
            {
                "_id": str(uuid.uuid4()),
                "name": "Learning Management System",
                "description": "A comprehensive learning management system with advanced features",
                "status": "active",
                "priority": "medium",
                "tenant_id": "tenant-001",
                "team_size": 6,
                "created_at": (datetime.utcnow() - timedelta(days=60)).isoformat() + "Z"
            }
        ]
        
        # Insert new projects
        for project in new_projects:
            # Check if project already exists
            existing = await db.projects.find_one({"name": project["name"], "tenant_id": "tenant-001"})
            if not existing:
                await db.projects.insert_one(project)
                print(f"✅ Added project: {project['name']}")
            else:
                print(f"⚠️  Project already exists: {project['name']}")
        
        # Check total projects for tenant-001
        total_projects = await db.projects.count_documents({"tenant_id": "tenant-001"})
        print(f"\n📊 Total projects for tenant-001: {total_projects}")
        
        # List all projects for tenant-001
        projects = await db.projects.find({"tenant_id": "tenant-001"}).to_list(length=100)
        print("\n📁 All projects for tenant-001:")
        for project in projects:
            print(f"  - {project['name']} ({project['status']})")
        
        await mongodb.disconnect()
        print("\n🎉 Projects updated successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(add_projects())