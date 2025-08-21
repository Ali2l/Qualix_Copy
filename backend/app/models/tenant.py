"""
Tenant-related Pydantic models for the Qualix application.

This module provides models for tenant management including tenant metadata
and tenant user management in the database-per-tenant architecture.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel as PydanticBaseModel, Field, EmailStr, validator

from .common import UserRole


class TenantStatus(str, Enum):
    """Enumeration of possible tenant statuses."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"


class TenantPlan(str, Enum):
    """Enumeration of tenant subscription plans."""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"


class Tenant(PydanticBaseModel):
    """
    Tenant model for storing tenant metadata in the master database.
    
    This model represents a tenant organization in the multi-tenant system.
    Each tenant gets its own database for data isolation.
    """
    id: Optional[str] = Field(None, description="Unique identifier for the tenant")
    name: str = Field(..., description="Display name of the tenant organization")
    subdomain: str = Field(..., description="Unique subdomain for tenant access")
    database_name: str = Field(..., description="Name of the tenant's dedicated database")
    database_uri: Optional[str] = Field(None, description="Connection URI for tenant database")
    
    # Contact and billing information
    contact_email: EmailStr = Field(..., description="Primary contact email for the tenant")
    contact_name: Optional[str] = Field(None, description="Primary contact person name")
    billing_email: Optional[EmailStr] = Field(None, description="Billing contact email")
    
    # Tenant configuration
    status: TenantStatus = Field(default=TenantStatus.ACTIVE, description="Current status of the tenant")
    plan: TenantPlan = Field(default=TenantPlan.FREE, description="Subscription plan")
    max_users: int = Field(default=5, description="Maximum number of users allowed")
    max_projects: int = Field(default=3, description="Maximum number of projects allowed")
    
    # Features and settings
    features: Dict[str, Any] = Field(default_factory=dict, description="Enabled features for the tenant")
    settings: Dict[str, Any] = Field(default_factory=dict, description="Tenant-specific settings")
    
    # Metadata
    created_at: Optional[datetime] = Field(None, description="Timestamp when the tenant was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when the tenant was last updated")
    created_by: Optional[str] = Field(None, description="ID of the user who created the tenant")
    
    # Usage tracking
    user_count: int = Field(default=0, description="Current number of users in the tenant")
    project_count: int = Field(default=0, description="Current number of projects in the tenant")
    last_activity: Optional[datetime] = Field(None, description="Timestamp of last activity in the tenant")

    @validator('subdomain')
    def validate_subdomain(cls, v):
        """Validate subdomain format."""
        if not v.islower():
            raise ValueError('Subdomain must be lowercase')
        if not v.isalnum() and '_' not in v and '-' not in v:
            raise ValueError('Subdomain can only contain letters, numbers, hyphens, and underscores')
        if len(v) < 3 or len(v) > 63:
            raise ValueError('Subdomain must be between 3 and 63 characters')
        return v

    @validator('database_name')
    def validate_database_name(cls, v):
        """Validate database name format."""
        if not v.startswith('qualix_tenant_'):
            raise ValueError('Database name must start with qualix_tenant_')
        return v

    class Config:
        """Pydantic configuration for the tenant model."""
        validate_assignment = True
        use_enum_values = True


class UserStatus(str, Enum):
    """Enumeration of possible user statuses within a tenant."""
    PENDING = "pending"
    APPROVED = "approved"
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


class TenantUser(PydanticBaseModel):
    """
    User model for storing user information within a tenant's database.
    
    This model represents a user within a specific tenant context.
    It's stored in the tenant's dedicated database for data isolation.
    """
    id: Optional[str] = Field(None, description="Unique identifier for the user within the tenant")
    firebase_uid: str = Field(..., description="Firebase Authentication user ID")
    
    # User profile information
    name: str = Field(..., description="Full name of the user")
    email: EmailStr = Field(..., description="Email address of the user")
    profile_picture_url: Optional[str] = Field(None, description="URL to user's profile picture")
    
    # Role and permissions
    role: UserRole = Field(..., description="User's role within the tenant")
    status: UserStatus = Field(default=UserStatus.PENDING, description="Current status of the user")
    
    # Permissions (granular control beyond roles)
    permissions: Dict[str, bool] = Field(default_factory=dict, description="Granular permission settings")
    
    # User preferences and settings
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User-specific preferences")
    
    # Additional user information
    department: Optional[str] = Field(None, description="Department or team the user belongs to")
    job_title: Optional[str] = Field(None, description="User's job title")
    phone: Optional[str] = Field(None, description="User's phone number")
    notes: Optional[str] = Field(None, description="Administrative notes about the user")
    
    # Authentication and security
    email_verified: bool = Field(default=False, description="Whether the user's email is verified")
    two_factor_enabled: bool = Field(default=False, description="Whether 2FA is enabled")
    last_login: Optional[datetime] = Field(None, description="Timestamp of last login")
    last_password_change: Optional[datetime] = Field(None, description="Timestamp of last password change")
    force_password_change: bool = Field(default=False, description="Whether user must change password on next login")
    
    # Invitation and onboarding
    invited_by: Optional[str] = Field(None, description="ID of the user who sent the invitation")
    invitation_sent_at: Optional[datetime] = Field(None, description="Timestamp when invitation was sent")
    invitation_accepted_at: Optional[datetime] = Field(None, description="Timestamp when invitation was accepted")
    onboarding_completed: bool = Field(default=False, description="Whether user has completed onboarding")
    
    # Activity tracking
    projects_assigned: List[str] = Field(default_factory=list, description="List of project IDs the user is assigned to")
    
    # Metadata
    created_at: Optional[datetime] = Field(None, description="Timestamp when the user was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when the user was last updated")
    created_by: Optional[str] = Field(None, description="ID of the user who created this user account")

    @validator('email')
    def validate_email_format(cls, v):
        """Additional email validation."""
        if not v or '@' not in v:
            raise ValueError('Valid email address is required')
        return v.lower()

    @validator('permissions')
    def validate_permissions(cls, v):
        """Validate permission structure."""
        # Define all possible permissions
        valid_permissions = {
            'canViewDashboard', 'canGenerateTests', 'canManageUserStories', 'canApproveTestCases',
            'canViewUsers', 'canCreateUsers', 'canEditUsers', 'canDeleteUsers', 'canManageRoles',
            'canManageIntegrations', 'canViewReports', 'canExportData', 'canManageSettings',
            'canViewAuditLogs', 'canManageTenants', 'canAccessAdminDashboard'
        }
        
        # Ensure all permission keys are valid
        for permission in v.keys():
            if permission not in valid_permissions:
                raise ValueError(f'Invalid permission: {permission}')
        
        return v

    class Config:
        """Pydantic configuration for the tenant user model."""
        validate_assignment = True
        use_enum_values = True


class TenantUserInvitation(PydanticBaseModel):
    """
    Model for managing user invitations within a tenant.
    
    This model tracks pending invitations sent to new users.
    """
    id: Optional[str] = Field(None, description="Unique identifier for the invitation")
    email: EmailStr = Field(..., description="Email address of the invited user")
    role: UserRole = Field(..., description="Role to be assigned to the invited user")
    
    # Invitation details
    invited_by: str = Field(..., description="ID of the user who sent the invitation")
    invitation_token: str = Field(..., description="Unique token for the invitation")
    expires_at: datetime = Field(..., description="Expiration timestamp for the invitation")
    
    # Status tracking
    status: str = Field(default="pending", description="Status of the invitation (pending, accepted, expired, cancelled)")
    sent_at: datetime = Field(..., description="Timestamp when invitation was sent")
    accepted_at: Optional[datetime] = Field(None, description="Timestamp when invitation was accepted")
    
    # Additional information
    personal_message: Optional[str] = Field(None, description="Personal message included in the invitation")
    notes: Optional[str] = Field(None, description="Administrative notes about the invitation")
    
    # Metadata
    created_at: Optional[datetime] = Field(None, description="Timestamp when the invitation was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when the invitation was last updated")

    class Config:
        """Pydantic configuration for the invitation model."""
        validate_assignment = True


# Request/Response models for API endpoints

class CreateTenantRequest(PydanticBaseModel):
    """Request model for creating a new tenant."""
    name: str = Field(..., description="Display name of the tenant organization")
    subdomain: str = Field(..., description="Unique subdomain for tenant access")
    contact_email: EmailStr = Field(..., description="Primary contact email for the tenant")
    contact_name: Optional[str] = Field(None, description="Primary contact person name")
    plan: TenantPlan = Field(default=TenantPlan.FREE, description="Subscription plan")


class UpdateTenantRequest(PydanticBaseModel):
    """Request model for updating tenant information."""
    name: Optional[str] = Field(None, description="Display name of the tenant organization")
    contact_email: Optional[EmailStr] = Field(None, description="Primary contact email for the tenant")
    contact_name: Optional[str] = Field(None, description="Primary contact person name")
    status: Optional[TenantStatus] = Field(None, description="Current status of the tenant")
    plan: Optional[TenantPlan] = Field(None, description="Subscription plan")
    max_users: Optional[int] = Field(None, description="Maximum number of users allowed")
    max_projects: Optional[int] = Field(None, description="Maximum number of projects allowed")
    features: Optional[Dict[str, Any]] = Field(None, description="Enabled features for the tenant")
    settings: Optional[Dict[str, Any]] = Field(None, description="Tenant-specific settings")


class CreateTenantUserRequest(PydanticBaseModel):
    """Request model for creating a new user within a tenant."""
    name: str = Field(..., description="Full name of the user")
    email: EmailStr = Field(..., description="Email address of the user")
    role: UserRole = Field(..., description="User's role within the tenant")
    status: UserStatus = Field(default=UserStatus.PENDING, description="Initial status of the user")
    department: Optional[str] = Field(None, description="Department or team the user belongs to")
    job_title: Optional[str] = Field(None, description="User's job title")
    notes: Optional[str] = Field(None, description="Administrative notes about the user")
    send_invitation: bool = Field(default=True, description="Whether to send an invitation email")


class UpdateTenantUserRequest(PydanticBaseModel):
    """Request model for updating user information within a tenant."""
    name: Optional[str] = Field(None, description="Full name of the user")
    role: Optional[UserRole] = Field(None, description="User's role within the tenant")
    status: Optional[UserStatus] = Field(None, description="Current status of the user")
    department: Optional[str] = Field(None, description="Department or team the user belongs to")
    job_title: Optional[str] = Field(None, description="User's job title")
    notes: Optional[str] = Field(None, description="Administrative notes about the user")
    permissions: Optional[Dict[str, bool]] = Field(None, description="Granular permission settings")
    preferences: Optional[Dict[str, Any]] = Field(None, description="User-specific preferences")


class TenantUserResponse(PydanticBaseModel):
    """Response model for tenant user information."""
    id: str
    name: str
    email: str
    role: UserRole
    status: UserStatus
    department: Optional[str]
    job_title: Optional[str]
    last_login: Optional[datetime]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    email_verified: bool
    onboarding_completed: bool


class InviteUserRequest(PydanticBaseModel):
    """Request model for inviting a new user to a tenant."""
    email: EmailStr = Field(..., description="Email address of the user to invite")
    role: UserRole = Field(..., description="Role to be assigned to the invited user")
    personal_message: Optional[str] = Field(None, description="Personal message to include in the invitation")
