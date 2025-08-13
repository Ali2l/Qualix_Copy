#!/usr/bin/env python3
"""
Seed dummy data for Qualix multi-tenant databases.
- Reads tenants from master DB (qualix.tenants)
- Optionally target a specific tenant via --tenant <slug>
- Optionally reset (drop + recreate) target collections via --reset

Collections seeded per tenant:
- projects (string _id)
- user_stories (string _id)
- generated_testcases (ObjectId _id, upsert by test_case_id)
- requests (string _id)
- sprint_mappings (string _id)
- users (ObjectId _id, upsert by uid)

Notes:
- Documents include tenant_id field (set to tenant slug) to satisfy legacy schema, even though DB-per-tenant no longer needs it.
- Timestamps use ISO8601 strings with Z.
"""

import os
import sys
import asyncio
import logging
import argparse
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("seed_dummy_data")

# MongoDB connection settings (match setup_tenant_dbs.py logic)
MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    MONGODB_HOST = os.getenv("MONGODB_HOST", "localhost")
    MONGODB_PORT = int(os.getenv("MONGODB_PORT", "27017"))
    MONGODB_USERNAME = os.getenv("MONGODB_USERNAME")
    MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD")
    if MONGODB_USERNAME and MONGODB_PASSWORD:
        MONGODB_URI = f"mongodb://{MONGODB_USERNAME}:{MONGODB_PASSWORD}@{MONGODB_HOST}:{MONGODB_PORT}"
    else:
        MONGODB_URI = f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}"

MASTER_DB_NAME = "qualix"


def iso(dt: Optional[datetime] = None) -> str:
    return (dt or datetime.utcnow()).isoformat() + "Z"


async def reset_collections(db) -> None:
    cols = [
        "projects",
        "user_stories",
        "generated_testcases",
        "requests",
        "sprint_mappings",
        "users",
    ]
    for c in cols:
        try:
            await db[c].drop()
            logger.info(f"Dropped collection: {db.name}.{c}")
        except Exception:
            pass
    # Recreate empty collections
    for c in cols:
        try:
            await db.create_collection(c)
            logger.info(f"Created collection: {db.name}.{c}")
        except Exception:
            # Already exists
            pass


def sample_datasets(slug: str) -> Dict[str, List[Dict[str, Any]]]:
    now = datetime.utcnow()
    t0 = iso(now)
    t1 = iso(now - timedelta(days=1))
    t2 = iso(now - timedelta(days=7))

    projects = [
        {
            "_id": "PRJ-1001",
            "name": "Qualix Web",
            "description": "Frontend application for Qualix",
            "priority": "High",
            "status": "active",
            "team_size": 6,
            "created_at": t2,
            "tenant_id": slug,
        },
        {
            "_id": "PRJ-1002",
            "name": "Qualix API",
            "description": "Backend services for Qualix",
            "priority": "Medium",
            "status": "active",
            "team_size": 4,
            "created_at": t1,
            "tenant_id": slug,
        },
        {
            "_id": "PRJ-1003",
            "name": "Qualix Mobile",
            "description": "Mobile app MVP",
            "priority": "Low",
            "status": "on_hold",
            "team_size": 2,
            "created_at": t0,
            "tenant_id": slug,
        },
    ]

    user_stories = [
        {
            "_id": "US-2001",
            "title": "User can log in",
            "summary": "As a user, I can log in to the system",
            "description": "Implement login using Firebase auth",
            "priority": "High",
            "status": "open",
            "project_id": "PRJ-1001",
            "sprint": "Sprint 1",
            "release": "R1",
            "cleaned": True,
            "created_at": t1,
            "tenant_id": slug,
        },
        {
            "_id": "US-2002",
            "title": "Admin views dashboard",
            "summary": "As an admin, I can view the dashboard",
            "description": "Dashboard with metrics and charts",
            "priority": "Medium",
            "status": "open",
            "project_id": "PRJ-1002",
            "sprint": "Sprint 1",
            "release": "R1",
            "cleaned": False,
            "created_at": t0,
            "tenant_id": slug,
        },
    ]

    test_cases = [
        {
            "test_case_id": "TC-3001",
            "title": "Login with valid credentials",
            "steps": [
                "Open login page",
                "Enter valid email and password",
                "Click login",
                "Verify dashboard is shown",
            ],
            "expected_result": "Dashboard is displayed",
            "status": "valid",
            "priority": "High",
            "approved": True,
            "project_id": "PRJ-1001",
            "user_story_id": "US-2001",
            "sprint": "Sprint 1",
            "release": "R1",
            "created_by": "seed@qualix.local",
            "created_at": t1,
            "updated_at": t0,
            "tenant_id": slug,
        },
        {
            "test_case_id": "TC-3002",
            "title": "Dashboard loads metrics",
            "steps": [
                "Login as admin",
                "Navigate to /dashboard",
                "Verify metrics are present",
            ],
            "expected_result": "Metrics show non-zero values",
            "status": "invalid",
            "priority": "Medium",
            "approved": False,
            "project_id": "PRJ-1002",
            "user_story_id": "US-2002",
            "sprint": "Sprint 1",
            "release": "R1",
            "created_by": "seed@qualix.local",
            "created_at": t0,
            "updated_at": t0,
            "tenant_id": slug,
        },
    ]

    requests = [
        {
            "_id": "REQ-4001",
            "email": "pm@demo.com",
            "name": "Demo PM",
            "reason": "Project management access",
            "requested_role": "project_manager",
            "status": "approved",
            "created_at": t2,
            "tenant_id": slug,
        },
        {
            "_id": "REQ-4002",
            "email": "qa@demo.com",
            "name": "QA Tester",
            "reason": "Testing features",
            "requested_role": "qa_tester",
            "status": "pending",
            "created_at": t1,
            "tenant_id": slug,
        },
    ]

    sprints = [
        {
            "_id": "SPR-5001",
            "project_id": "PRJ-1001",
            "sprint_name": "Sprint 1",
            "start_date": (now - timedelta(days=14)).date().isoformat(),
            "end_date": (now - timedelta(days=1)).date().isoformat(),
            "created_at": t2,
            "tenant_id": slug,
        },
        {
            "_id": "SPR-5002",
            "project_id": "PRJ-1002",
            "sprint_name": "Sprint 2",
            "start_date": (now + timedelta(days=1)).date().isoformat(),
            "end_date": (now + timedelta(days=14)).date().isoformat(),
            "created_at": t0,
            "tenant_id": slug,
        },
    ]

    users = [
        {
            # _id is ObjectId (set on insert)
            "uid": "uid-superadmin-demo",
            "email": "superadmin@qualix.com",
            "name": "Super Admin",
            "requested_role": "super_admin",
            "role": "super_admin",
            "status": "approved",
            "created_at": t2,
            "approved_at": t1,
            "tenant_id": slug,
        },
        {
            "uid": "uid-pm-demo",
            "email": "pm@demo.com",
            "name": "Demo PM",
            "requested_role": "project_manager",
            "role": "project_manager",
            "status": "approved",
            "created_at": t2,
            "approved_at": t1,
            "tenant_id": slug,
        },
        {
            "uid": "uid-qa-demo",
            "email": "qa@demo.com",
            "name": "QA Tester",
            "requested_role": "qa_tester",
            "role": None,
            "status": "pending",
            "created_at": t1,
            "tenant_id": slug,
        },
    ]

    return {
        "projects": projects,
        "user_stories": user_stories,
        "generated_testcases": test_cases,
        "requests": requests,
        "sprint_mappings": sprints,
        "users": users,
    }


async def upsert_tenant_data(client: AsyncIOMotorClient, tenant: Dict[str, Any], reset: bool) -> None:
    slug = tenant.get("slug")
    db_name = tenant.get("db_name")
    if not slug or not db_name:
        logger.warning("Skipping tenant with missing slug/db_name: %s", tenant)
        return

    db = client[db_name]
    logger.info("Seeding tenant '%s' -> DB '%s'", slug, db_name)

    if reset:
        await reset_collections(db)

    data = sample_datasets(slug)

    # Projects (replace by _id)
    for doc in data["projects"]:
        await db.projects.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    # User stories (replace by _id)
    for doc in data["user_stories"]:
        await db.user_stories.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    # Generated testcases (upsert by test_case_id; setOnInsert _id)
    for doc in data["generated_testcases"]:
        filt = {"test_case_id": doc["test_case_id"]}
        set_doc = {k: v for k, v in doc.items() if k != "_id"}
        await db.generated_testcases.update_one(
            filt,
            {"$set": set_doc, "$setOnInsert": {"_id": ObjectId()}},
            upsert=True,
        )

    # Requests (replace by _id)
    for doc in data["requests"]:
        await db.requests.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    # Sprint mappings (replace by _id)
    for doc in data["sprint_mappings"]:
        await db.sprint_mappings.replace_one({"_id": doc["_id"]}, doc, upsert=True)

    # Users (upsert by uid; setOnInsert _id)
    for doc in data["users"]:
        filt = {"uid": doc["uid"]}
        set_doc = {k: v for k, v in doc.items() if k != "_id"}
        await db.users.update_one(
            filt,
            {"$set": set_doc, "$setOnInsert": {"_id": ObjectId()}},
            upsert=True,
        )

    logger.info("Done seeding tenant '%s'", slug)


async def main_async(only_tenant: Optional[str], reset: bool) -> None:
    client = AsyncIOMotorClient(MONGODB_URI)
    try:
        await client.admin.command("ping")
        logger.info("Connected to MongoDB")

        master_db = client[MASTER_DB_NAME]
        tenants = await master_db.tenants.find({}).to_list(None)
        if not tenants:
            logger.error("No tenants found in %s.tenants. Run setup_tenant_dbs.py first.", MASTER_DB_NAME)
            sys.exit(1)

        for t in tenants:
            if only_tenant and t.get("slug") != only_tenant:
                continue
            await upsert_tenant_data(client, t, reset)

        logger.info("Seeding completed successfully")
    finally:
        client.close()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Seed dummy data for Qualix tenant DBs")
    p.add_argument("--tenant", dest="tenant", help="Seed only this tenant slug", default=None)
    p.add_argument("--reset", dest="reset", help="Drop and recreate seeded collections", action="store_true")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    asyncio.run(main_async(args.tenant, args.reset))


if __name__ == "__main__":
    main()
