"""
Tenant provisioning service for Qualix.

Provides utilities to clone master template collections into a new
tenant-specific MongoDB database and apply required indexes.

Idempotent by design: existing collections with documents are skipped,
and index creation is safe to call multiple times.
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Dict, List, Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError
from pymongo import ASCENDING, DESCENDING

from ..db.tenant_router import tenant_router

logger = logging.getLogger(__name__)

# Collections to clone from master template
TEMPLATE_COLLECTIONS: List[str] = [
    "projects",
    "user_stories",
    "generated_testcases",
    "requests",
    "sprint_mappings",
    "users",
    "settings",
    "integrations",
    "audit_logs",
    "ai_jobs",
]

# Index specifications for tenant collections
INDEXES: Dict[str, List[Dict[str, Any]]] = {
    "users": [
        {"keys": [("email", ASCENDING)], "unique": True, "name": "email_unique"},
        {"keys": [("uid", ASCENDING)], "name": "uid_index"},
    ],
    "projects": [
        {"keys": [("name", ASCENDING)], "name": "name_index"},
        {"keys": [("created_at", DESCENDING)], "name": "created_at_desc"},
    ],
    "user_stories": [
        {"keys": [("project_id", ASCENDING)], "name": "project_id_index"},
        {"keys": [("created_at", DESCENDING)], "name": "created_at_desc"},
    ],
    "generated_testcases": [
        {"keys": [("user_story_id", ASCENDING)], "name": "user_story_id_index"},
        {"keys": [("created_at", DESCENDING)], "name": "created_at_desc"},
    ],
    "audit_logs": [
        {"keys": [("timestamp", DESCENDING)], "name": "timestamp_desc"},
        {"keys": [("user_id", ASCENDING)], "name": "user_id_index"},
    ],
}


async def apply_indexes(tenant_db: AsyncIOMotorDatabase) -> Dict[str, List[str]]:
    """Create indexes for tenant collections.

    Returns a mapping of collection -> created index names.
    """
    created: Dict[str, List[str]] = {}

    for collection_name, specs in INDEXES.items():
        col = tenant_db[collection_name]
        created.setdefault(collection_name, [])
        for spec in specs:
            keys = spec.get("keys", [])
            unique = spec.get("unique", False)
            name = spec.get("name")
            try:
                index_name = await col.create_index(keys, unique=unique, name=name)
                created[collection_name].append(index_name)
            except Exception as e:
                # create_index is idempotent; log and continue on errors
                logger.warning(
                    f"Index creation skipped/failed for {collection_name} {keys}: {e}"
                )
    return created


async def clone_master_to_tenant(slug: str, db_name: str) -> Dict[str, Any]:
    """Clone template data from master DB into the tenant DB and apply indexes.

    Args:
        slug: Tenant slug (for logging only)
        db_name: Target tenant DB name

    Returns:
        Summary dict of provisioning actions.
    """
    master_db = tenant_router.get_master_db()
    tenant_db = tenant_router.get_tenant_db(db_name)

    created: List[str] = []
    skipped: List[str] = []
    copied_counts: Dict[str, int] = {}

    for collection_name in TEMPLATE_COLLECTIONS:
        src = master_db[collection_name]
        dst = tenant_db[collection_name]

        try:
            # Skip if destination already has documents
            dst_count = await dst.estimated_document_count()
            if dst_count and dst_count > 0:
                skipped.append(collection_name)
                copied_counts[collection_name] = 0
                continue

            # Copy documents in batches to avoid memory spikes
            total_inserted = 0
            cursor = src.find({})
            batch: List[Dict[str, Any]] = []
            batch_size = 500
            async for doc in cursor:
                # Remove tenant-specific fields if present in template
                doc.pop("tenant_id", None)
                # Insert as-is, including _id to keep template references stable
                batch.append(doc)
                if len(batch) >= batch_size:
                    if batch:
                        try:
                            result = await dst.insert_many(batch, ordered=False)
                            total_inserted += len(result.inserted_ids)
                        except DuplicateKeyError:
                            # If rerun, duplicates may occur; ignore
                            pass
                        batch = []
            if batch:
                try:
                    result = await dst.insert_many(batch, ordered=False)
                    total_inserted += len(result.inserted_ids)
                except DuplicateKeyError:
                    pass

            created.append(collection_name)
            copied_counts[collection_name] = total_inserted
        except Exception as e:
            logger.error(
                f"Error cloning collection '{collection_name}' for tenant '{slug}': {e}"
            )
            # Do not fail entire provisioning; mark as skipped
            skipped.append(collection_name)
            copied_counts[collection_name] = 0

    # Apply indexes last
    indexes = await apply_indexes(tenant_db)

    summary = {
        "tenant": slug,
        "db_name": db_name,
        "created_collections": created,
        "skipped_collections": skipped,
        "copied_counts": copied_counts,
        "indexes": indexes,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

    logger.info(
        f"Tenant provisioned: slug={slug} db={db_name} created={len(created)} skipped={len(skipped)}"
    )
    return summary


__all__ = ["clone_master_to_tenant", "apply_indexes", "TEMPLATE_COLLECTIONS"]
