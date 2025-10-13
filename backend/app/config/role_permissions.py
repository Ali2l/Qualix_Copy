"""Role-based permission definitions for Qualix."""

from typing import Dict, List
from datetime import datetime

# Permission definitions for each role
ROLE_PERMISSIONS: Dict[str, Dict[str, bool]] = {
    "super_admin": {
        "dashboard": True,
        "generate_tests": True,
        "manage_users": True,
        "edit_users": True,
        "reports": True,
        "settings": True,
        "advanced_reports": True,
        "system_settings": True,
        "tenant_management": True,
        "user_permissions": True,
    },
    
    "tenant_admin": {
        "dashboard": True,
        "generate_tests": True,
        "manage_users": True,
        "edit_users": True,
        "reports": True,
        "settings": True,
        "advanced_reports": True,
        "system_settings": False,
        "tenant_management": False,
        "user_permissions": True,
    },
    
    "project_manager": {
        "dashboard": True,
        "generate_tests": True,
        "manage_users": False,
        "edit_users": True,
        "reports": True,
        "settings": False,
        "advanced_reports": True,
        "system_settings": False,
        "tenant_management": False,
        "user_permissions": False,
    },
    
    "qa_engineer": {
        "dashboard": True,
        "generate_tests": True,
        "manage_users": False,
        "edit_users": False,
        "reports": True,
        "settings": False,
        "advanced_reports": False,
        "system_settings": False,
        "tenant_management": False,
        "user_permissions": False,
    },
    
    "viewer": {
        "dashboard": True,
        "generate_tests": False,
        "manage_users": False,
        "edit_users": False,
        "reports": True,
        "settings": False,
        "advanced_reports": False,
        "system_settings": False,
        "tenant_management": False,
        "user_permissions": False,
    }
}

# Permission descriptions for UI
PERMISSION_DESCRIPTIONS: Dict[str, str] = {
    "dashboard": "Access to main dashboard and overview",
    "generate_tests": "AI-powered test case generation",
    "manage_users": "Create, delete, and manage user accounts",
    "edit_users": "Edit user profiles and basic information",
    "reports": "Access to basic reporting features",
    "settings": "Access to application settings",
    "advanced_reports": "Access to advanced analytics and reports",
    "system_settings": "Access to system-wide configuration",
    "tenant_management": "Manage tenant settings and configuration",
    "user_permissions": "Manage individual user permissions",
}

# Permission categories for UI grouping
PERMISSION_CATEGORIES: Dict[str, List[str]] = {
    "Core Access": ["dashboard", "generate_tests"],
    "User Management": ["manage_users", "edit_users", "user_permissions"],
    "Reporting": ["reports", "advanced_reports"],
    "Configuration": ["settings", "system_settings", "tenant_management"],
}

def get_role_permissions(role: str) -> Dict[str, bool]:
    """Get default permissions for a role."""
    return ROLE_PERMISSIONS.get(role, {})

def get_all_permissions() -> List[str]:
    """Get list of all available permissions."""
    if not ROLE_PERMISSIONS:
        return []
    
    # Get all unique permissions across all roles
    all_perms = set()
    for perms in ROLE_PERMISSIONS.values():
        all_perms.update(perms.keys())
    
    return sorted(list(all_perms))

def validate_permission(permission: str) -> bool:
    """Check if a permission is valid."""
    return permission in get_all_permissions()

def validate_role(role: str) -> bool:
    """Check if a role is valid."""
    return role in ROLE_PERMISSIONS

# Version tracking for permission schema changes
PERMISSION_SCHEMA_VERSION = 1
PERMISSION_SCHEMA_UPDATED = datetime(2025, 10, 13, 16, 30, 0)
