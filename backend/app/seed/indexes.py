"""
MongoDB index definitions for Qualix collections.

This module centralizes index specifications used during tenant database
provisioning. It is intentionally light and safe to run multiple times.
"""
from typing import Dict, List, Any, Tuple
from pymongo import ASCENDING, DESCENDING

# Index spec format
# {
#   "collection_name": [
#       {"keys": [("field", ASCENDING|DESCENDING), ...], "unique": bool, "name": Optional[str]}
#   ]
# }

INDEXES: Dict[str, List[Dict[str, Any]]] = {
    "projects": [
        {"keys": [("name", ASCENDING)], "unique": False},
        {"keys": [("status", ASCENDING)], "unique": False},
        {"keys": [("created_at", DESCENDING)], "unique": False},
    ],
    "user_stories": [
        {"keys": [("project_id", ASCENDING)], "unique": False},
        {"keys": [("status", ASCENDING)], "unique": False},
        {"keys": [("created_at", DESCENDING)], "unique": False},
    ],
    "generated_testcases": [
        {"keys": [("user_story_id", ASCENDING)], "unique": False},
        {"keys": [("created_at", DESCENDING)], "unique": False},
    ],
    "requests": [
        {"keys": [("type", ASCENDING), ("status", ASCENDING)], "unique": False},
        {"keys": [("created_at", DESCENDING)], "unique": False},
    ],
    "sprint_mappings": [
        {"keys": [("sprint_id", ASCENDING)], "unique": False},
    ],
    "users": [
        {"keys": [("email", ASCENDING)], "unique": True},
        {"keys": [("role", ASCENDING)], "unique": False},
        {"keys": [("created_at", DESCENDING)], "unique": False},
    ],
    "settings": [
        {"keys": [("key", ASCENDING)], "unique": True},
    ],
    "integrations": [
        {"keys": [("provider", ASCENDING)], "unique": False},
        {"keys": [("enabled", ASCENDING)], "unique": False},
    ],
    "audit_logs": [
        {"keys": [("created_at", DESCENDING)], "unique": False},
        {"keys": [("actor_uid", ASCENDING)], "unique": False},
    ],
    "ai_jobs": [
        {"keys": [("status", ASCENDING)], "unique": False},
        {"keys": [("created_at", DESCENDING)], "unique": False},
    ],
}

__all__ = ["INDEXES"]
