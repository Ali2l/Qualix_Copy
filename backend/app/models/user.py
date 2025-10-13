"""User model and related schemas for Qualix."""

from typing import Dict, Optional, List, Any
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    """User roles in the system."""
    SUPER_ADMIN = "super_admin"
    TENANT_ADMIN = "tenant_admin"
    PROJECT_MANAGER = "project_manager"
    QA_ENGINEER = "qa_engineer"
    VIEWER = "viewer"

class UserStatus(str, Enum):
    """User status in the system."""
    PENDING = "pending"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REJECTED = "rejected"

class UserBase(BaseModel):
    """Base user model with common fields."""
    email: EmailStr
    name: str
    role: UserRole
    status: UserStatus = UserStatus.PENDING

class UserCreate(UserBase):
    """Model for creating a new user."""
    password: str
    
class UserUpdate(BaseModel):
    """Model for updating user information."""
    name: Optional[str] = None
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None

class UserPermissionOverride(BaseModel):
    """Model for individual permission overrides."""
    permission: str
    value: bool
    updated_at: datetime
    updated_by: str

class User(UserBase):
    """Complete user model."""
    uid: str = Field(..., description="Firebase Auth UID")
    firebase_uid: Optional[str] = Field(None, description="Firebase Auth UID (duplicate for legacy)")
    
    # Permission system
    permission_overrides: Optional[Dict[str, bool]] = Field(
        default_factory=dict,
        description="Individual permission overrides"
    )
    permissions_updated_at: Optional[datetime] = None
    permissions_updated_by: Optional[str] = None
    
    # Audit fields
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None
    
    # Access request fields (for users who signed up)
    requested_role: Optional[UserRole] = None
    approved_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    rejected_by: Optional[str] = None
    
    class Config:
        """Pydantic model configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat() + 'Z' if v else None
        }
        use_enum_values = True

class UserResponse(BaseModel):
    """User response model for API endpoints."""
    uid: str
    email: str
    name: str
    role: UserRole
    status: UserStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Permission info
    has_permission_overrides: bool = False
    permissions_updated_at: Optional[datetime] = None
    permissions_updated_by: Optional[str] = None
    
    class Config:
        """Pydantic model configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat() + 'Z' if v else None
        }
        use_enum_values = True

class UserPermissions(BaseModel):
    """Model for user's resolved permissions."""
    uid: str
    role: UserRole
    permissions: Dict[str, bool]
    overrides: Dict[str, bool] = Field(default_factory=dict)
    last_updated: Optional[datetime] = None
    
    class Config:
        """Pydantic model configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat() + 'Z' if v else None
        }
        use_enum_values = True

class BulkPermissionUpdate(BaseModel):
    """Model for bulk permission updates."""
    user_uids: List[str]
    permission: str
    value: bool
    
class PermissionUpdateRequest(BaseModel):
    """Model for single permission update."""
    permission: str
    value: bool

class RoleChangeRequest(BaseModel):
    """Model for role change request."""
    new_role: UserRole
    clear_overrides: bool = True

# Utility functions for user model
def create_user_document(user_data: UserCreate, firebase_uid: str, created_by: str = "system") -> Dict[str, Any]:
    """Create a user document for MongoDB insertion."""
    return {
        "uid": firebase_uid,
        "firebase_uid": firebase_uid,
        "email": user_data.email,
        "name": user_data.name,
        "role": user_data.role.value,
        "status": user_data.status.value,
        "permission_overrides": {},
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "created_by": created_by,
        "permissions_updated_at": None,
        "permissions_updated_by": None
    }

def sanitize_user_document(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize user document from MongoDB."""
    if not doc:
        return {}
    
    # Convert _id to uid if needed
    if "_id" in doc and "uid" not in doc:
        doc["uid"] = str(doc["_id"])
    
    # Remove MongoDB internal fields
    doc.pop("_id", None)
    
    # Ensure permission_overrides exists
    if "permission_overrides" not in doc:
        doc["permission_overrides"] = {}
    
    return doc
