"""
Admin tenant management routes for Qualix.

Provides a Super Admin endpoint to create tenants, provision tenant databases,
and set up initial admin user with Firebase claims.
"""
from typing import Dict, Any, Optional, List
import logging
import os
from datetime import datetime

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr
from bson import ObjectId
from firebase_admin import auth as fb_auth
import firebase_admin

from ..middleware.auth_middleware import get_current_user, require_role, FIREBASE_INITIALIZED
from ..db.tenant_router import tenant_router
from ..services.tenant_provisioner import clone_master_to_tenant
from ..utils.firebase_auth import set_custom_claims

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin/tenants", tags=["admin-tenants"]) 

def _to_iso(value):
    """Safely convert datetime or string to ISO-8601 string.
    Returns None if value is falsy or cannot be converted.
    """
    if not value:
        return None
    try:
        if isinstance(value, datetime):
            return value.isoformat() + "Z"
        if isinstance(value, str):
            # Assume already a string representation; return as-is.
            return value
    except Exception:
        pass
    return None

class TenantCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: str = Field(..., min_length=2, max_length=50, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = Field(None, max_length=500)
    initial_admin_email: str  # Using str instead of EmailStr to avoid DNS validation hang
    password: str = Field(..., min_length=8, max_length=128)
    initial_admin_name: Optional[str] = None
    logo_url: Optional[str] = None
    logo_base64: Optional[str] = None
    logo_mime_type: Optional[str] = None
    send_welcome_email: bool = True
    enable_analytics: bool = True

class TenantUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    status: Optional[str] = Field(None, pattern=r"^(active|inactive|suspended)$")
    logo_url: Optional[str] = None
    logo_base64: Optional[str] = None
    logo_mime_type: Optional[str] = None

class TenantPermissionsRequest(BaseModel):
    canCreateUsers: bool = True
    canDeleteUsers: bool = True
    canManageRoles: bool = True
    canAccessAnalytics: bool = True
    canExportData: bool = True
    canViewAuditLogs: bool = True
    canManageIntegrations: bool = True
    canManageProjects: bool = True
    canConfigureSettings: bool = True
    maxStorageGB: int = Field(100, ge=1, le=10000)
    maxAPICallsPerMonth: int = Field(50000, ge=1000, le=10000000)
    maxConcurrentUsers: int = Field(100, ge=1, le=10000)


@router.post("/", status_code=status.HTTP_201_CREATED)
@require_role("super_admin")  # Only super admins can create tenants
async def create_tenant(payload: TenantCreateRequest, request: Request):
    """
    Create a new tenant - simplified version for testing.
    """
    try:
        # Validate and normalize slug
        slug = payload.slug.lower()
        name = payload.name.strip()
        email = str(payload.initial_admin_email).lower()

        # Compute db name and onboarding URLs (prod and local)
        db_name = f"{slug}_qualix"
        prod_domain = os.getenv("PROD_BASE_DOMAIN", "qualix.com")
        local_domain = os.getenv("LOCAL_BASE_DOMAIN", "qualix.local")
        frontend_port = os.getenv("FRONTEND_PORT", "3000")
        local_protocol = os.getenv("FRONTEND_PROTOCOL", "http")

        onboarding_url = f"https://{slug}.{prod_domain}"
        onboarding_url_local = f"{local_protocol}://{slug}.{local_domain}:{frontend_port}"

        # Master DB and tenants collection
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]

        # Prepare optional logo subdocument
        logo_subdoc: Optional[Dict[str, Any]] = None
        if payload.logo_base64:
            logo_subdoc = {
                "mime": payload.logo_mime_type or "image/png",
                "data_base64": payload.logo_base64,
            }

        # Check if tenant already exists
        existing = await tenants_col.find_one({"slug": slug})
        if existing:
            tenant_id = str(existing.get("_id"))
            logger.info(f"Tenant {slug} already exists, updating if needed")
        else:
            # Insert new tenant metadata with all fields
            tenant_doc = {
                "name": name,
                "slug": slug,
                "description": payload.description,
                "db_name": db_name,
                "status": "active",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "settings": {
                    "send_welcome_email": payload.send_welcome_email,
                    "enable_analytics": payload.enable_analytics,
                },
                "admin_email": email,
                "logo_url": payload.logo_url,
                "logo": logo_subdoc,
            }
            result = await tenants_col.insert_one(tenant_doc)
            tenant_id = str(result.inserted_id)
            logger.info(f"Created tenant metadata: {tenant_id} ({name}) with slug: {slug}")

        # Create tenant database by provisioning from master template
        provision_summary = await clone_master_to_tenant(slug=slug, db_name=db_name)
        logger.info(f"Tenant database provisioned: {provision_summary}")

        # Setup Firebase admin user (always create Firebase users for tenant admins)
        uid: Optional[str] = None
        firebase_error: Optional[str] = None
        
        # Check if Firebase is initialized
        if not FIREBASE_INITIALIZED:
            error_msg = "Firebase Admin SDK is not initialized. Check GOOGLE_APPLICATION_CREDENTIALS."
            logger.error(f"[FIREBASE] ❌ {error_msg}")
            firebase_error = error_msg
            uid = f"dev-{email}"
        elif not firebase_admin._apps:
            error_msg = "Firebase Admin SDK apps list is empty."
            logger.error(f"[FIREBASE] ❌ {error_msg}")
            firebase_error = error_msg
            uid = f"dev-{email}"
        else:
            try:
                logger.info(f"[FIREBASE] Starting Firebase user creation for: {email}")
                
                # Check if user already exists in Firebase
                try:
                    user = fb_auth.get_user_by_email(email)
                    uid = user.uid
                    logger.info(f"[FIREBASE] Existing Firebase user found: {email} (UID: {uid})")
                    
                    # Update existing user with new password and display name
                    user = fb_auth.update_user(
                        uid,
                        password=payload.password,
                        display_name=payload.initial_admin_name or name,
                        email_verified=False,
                        disabled=False
                    )
                    logger.info(f"[FIREBASE] ✅ Updated existing Firebase user: {email}")
                    
                except fb_auth.UserNotFoundError:
                    logger.info(f"[FIREBASE] User not found, creating new Firebase user: {email}")
                    
                    # Create new Firebase user following Firebase documentation
                    try:
                        user = fb_auth.create_user(
                            email=email,
                            email_verified=False,
                            password=payload.password,
                            display_name=payload.initial_admin_name or name,
                            disabled=False
                        )
                        uid = user.uid
                        logger.info(f"[FIREBASE] ✅ Successfully created new Firebase user: {email} (UID: {uid})")
                    except Exception as create_error:
                        logger.error(f"[FIREBASE] ❌ Failed to create Firebase user: {create_error}", exc_info=True)
                        raise

                # Set custom claims for tenant admin
                claims = {
                    "tenant_id": tenant_id,
                    "role": "tenant_admin",
                    "approved": True,
                    "require_password_change": True,  # Force password change on first login
                }
                
                logger.info(f"[FIREBASE] Setting custom claims: {claims}")
                fb_auth.set_custom_user_claims(uid, claims)
                logger.info(f"[FIREBASE] ✅ Set Firebase custom claims for user: {email}")

            except Exception as e:
                logger.error(f"[FIREBASE] ❌ Firebase user setup FAILED for {email}: {e}", exc_info=True)
                firebase_error = str(e)
                # Fallback to dev uid but continue with tenant creation
                uid = f"dev-{email}"
                logger.warning(f"[FIREBASE] Using fallback UID: {uid}")

        # Insert initial admin user in tenant database
        tenant_db = tenant_router.get_tenant_db(db_name)
        users_col = tenant_db["users"]
        
        now = datetime.utcnow()
        await users_col.update_one(
            {"email": email},
            {
                "$setOnInsert": {"uid": uid, "created_at": now},
                "$set": {
                    "email": email,
                    "name": payload.initial_admin_name or name,
                    "role": "tenant_admin",
                    "approved": True,
                    "tenant_id": tenant_id,
                    "updated_at": now,
                },
            },
            upsert=True,
        )
        logger.info(f"Created tenant admin user in tenant database: {email}")

        response = {
            "success": True,
            "tenant": {
                "id": tenant_id,
                "name": name,
                "slug": slug,
                "description": payload.description,
                "db_name": db_name,
                "onboarding_url": onboarding_url,
                "onboarding_url_local": onboarding_url_local,
            },
            "provisioning": provision_summary,
            "firebase_uid": uid,
            "firebase_error": firebase_error,
            "message": "Tenant created successfully with database and admin user" if not firebase_error else f"Tenant created but Firebase setup had issues: {firebase_error}"
        }
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=response)

    except Exception as e:
        logger.exception(f"Tenant creation failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Tenant creation failed: {str(e)}")


@router.get("/", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def list_tenants(request: Request):
    """
    List all tenants with basic information for the Super Admin UI.

    Returns a list of tenants with URLs for onboarding and status info.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]

        prod_domain = os.getenv("PROD_BASE_DOMAIN", "qualix.com")
        local_domain = os.getenv("LOCAL_BASE_DOMAIN", "qualix.local")
        frontend_port = os.getenv("FRONTEND_PORT", "3000")
        local_protocol = os.getenv("FRONTEND_PROTOCOL", "http")

        items: List[Dict[str, Any]] = []
        async for doc in tenants_col.find({}).sort("created_at", -1):
            slug = doc.get("slug")
            items.append({
                "id": str(doc.get("_id")),
                "name": doc.get("name"),
                "slug": slug,
                "db_name": doc.get("db_name"),
                "status": doc.get("status", "active"),
                "created_at": _to_iso(doc.get("created_at")),
                "updated_at": _to_iso(doc.get("updated_at")),
                "onboarding_url": f"https://{slug}.{prod_domain}",
                "onboarding_url_local": f"{local_protocol}://{slug}.{local_domain}:{frontend_port}",
                "has_logo": bool(doc.get("logo") or doc.get("logo_url")),
                "logo_url": doc.get("logo_url"),
                # Include logo subdocument if present so UI can render it
                "logo": doc.get("logo"),
            })

        return {"tenants": items}
    except Exception as e:
        logger.exception(f"Failed to list tenants: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to list tenants")

@router.get("/{tenant_id}", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def get_tenant(tenant_id: str, request: Request):
    """
    Get detailed information about a specific tenant.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]
        
        # Validate ObjectId format
        try:
            obj_id = ObjectId(tenant_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tenant ID format")
        
        tenant = await tenants_col.find_one({"_id": obj_id})
        if not tenant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
        
        prod_domain = os.getenv("PROD_BASE_DOMAIN", "qualix.com")
        local_domain = os.getenv("LOCAL_BASE_DOMAIN", "qualix.local")
        frontend_port = os.getenv("FRONTEND_PORT", "3000")
        local_protocol = os.getenv("FRONTEND_PROTOCOL", "http")
        slug = tenant.get("slug")
        
        result = {
            "id": str(tenant.get("_id")),
            "name": tenant.get("name"),
            "slug": slug,
            "db_name": tenant.get("db_name"),
            "status": tenant.get("status", "active"),
            "created_at": _to_iso(tenant.get("created_at")),
            "updated_at": _to_iso(tenant.get("updated_at")),
            "onboarding_url": f"https://{slug}.{prod_domain}",
            "onboarding_url_local": f"{local_protocol}://{slug}.{local_domain}:{frontend_port}",
            "has_logo": bool(tenant.get("logo") or tenant.get("logo_url")),
            "logo_url": tenant.get("logo_url"),
            "settings": tenant.get("settings", {})
        }
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get tenant {tenant_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get tenant")


@router.put("/{tenant_id}", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def update_tenant(tenant_id: str, payload: TenantUpdateRequest, request: Request):
    """
    Update tenant information.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]
        
        # Validate ObjectId format
        try:
            obj_id = ObjectId(tenant_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tenant ID format")
        
        # Check if tenant exists
        existing = await tenants_col.find_one({"_id": obj_id})
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
        
        # Build update document
        updates: Dict[str, Any] = {"updated_at": datetime.utcnow()}
        
        if payload.name is not None:
            updates["name"] = payload.name.strip()
        
        if payload.status is not None:
            updates["status"] = payload.status
        
        if payload.logo_url is not None:
            updates["logo_url"] = payload.logo_url
        
        # Handle logo upload
        if payload.logo_base64:
            logo_subdoc = {
                "mime": payload.logo_mime_type or "image/png",
                "data_base64": payload.logo_base64,
            }
            updates["logo"] = logo_subdoc
        
        # Perform update
        result = await tenants_col.update_one({"_id": obj_id}, {"$set": updates})
        
        if result.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No changes were made")
        
        # Return updated tenant
        updated_tenant = await tenants_col.find_one({"_id": obj_id})
        prod_domain = os.getenv("PROD_BASE_DOMAIN", "qualix.com")
        local_domain = os.getenv("LOCAL_BASE_DOMAIN", "qualix.local")
        frontend_port = os.getenv("FRONTEND_PORT", "3000")
        local_protocol = os.getenv("FRONTEND_PROTOCOL", "http")
        slug = updated_tenant.get("slug")
        
        response = {
            "id": str(updated_tenant.get("_id")),
            "name": updated_tenant.get("name"),
            "slug": slug,
            "db_name": updated_tenant.get("db_name"),
            "status": updated_tenant.get("status", "active"),
            "created_at": _to_iso(updated_tenant.get("created_at")),
            "updated_at": _to_iso(updated_tenant.get("updated_at")),
            "onboarding_url": f"https://{slug}.{prod_domain}",
            "onboarding_url_local": f"{local_protocol}://{slug}.{local_domain}:{frontend_port}",
            "has_logo": bool(updated_tenant.get("logo") or updated_tenant.get("logo_url")),
            "logo_url": updated_tenant.get("logo_url")
        }
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to update tenant {tenant_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update tenant")


@router.get("/{tenant_id}/stats", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def get_tenant_stats(tenant_id: str, request: Request):
    """
    Get tenant statistics (projects, users, user stories, test cases count).
    Used before deletion to show what will be affected.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]
        
        # Validate ObjectId format
        try:
            obj_id = ObjectId(tenant_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tenant ID format")
        
        # Check if tenant exists
        tenant = await tenants_col.find_one({"_id": obj_id})
        if not tenant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
        
        db_name = tenant.get("db_name")
        
        # Get tenant database and count documents
        tenant_db = tenant_router.get_tenant_db(db_name)
        
        projects_count = await tenant_db["projects"].count_documents({})
        users_count = await tenant_db["users"].count_documents({})
        user_stories_count = await tenant_db["user_stories"].count_documents({})
        test_cases_count = await tenant_db["generated_testcases"].count_documents({})
        
        return {
            "tenant_id": tenant_id,
            "tenant_name": tenant.get("name"),
            "stats": {
                "projects": projects_count,
                "users": users_count,
                "user_stories": user_stories_count,
                "test_cases": test_cases_count
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get tenant stats {tenant_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get tenant stats")


@router.delete("/{tenant_id}", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def delete_tenant(tenant_id: str, request: Request):
    """
    Delete a tenant and optionally its database.
    WARNING: This is a destructive operation.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]
        
        # Validate ObjectId format
        try:
            obj_id = ObjectId(tenant_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tenant ID format")
        
        # Check if tenant exists and get tenant info
        tenant = await tenants_col.find_one({"_id": obj_id})
        if not tenant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
        
        db_name = tenant.get("db_name")
        
        # Delete tenant from master database
        result = await tenants_col.delete_one({"_id": obj_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to delete tenant")
        
        # TODO: Consider adding option to drop tenant database
        # For safety, we're not automatically dropping the tenant database
        # This could be added as a query parameter for complete deletion
        
        logger.info(f"Tenant {tenant_id} ({tenant.get('name')}) deleted from master database")
        
        return {
            "success": True,
            "message": f"Tenant '{tenant.get('name')}' deleted successfully",
            "tenant_id": tenant_id,
            "note": "Tenant database was preserved. Contact administrator for complete removal if needed."
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to delete tenant {tenant_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete tenant")


@router.get("/{tenant_id}/permissions", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def get_tenant_permissions(tenant_id: str, request: Request):
    """
    Get permissions for a specific tenant.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]
        
        # Validate ObjectId format
        try:
            obj_id = ObjectId(tenant_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tenant ID format")
        
        tenant = await tenants_col.find_one({"_id": obj_id})
        if not tenant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
        
        # Get permissions from tenant settings or use defaults
        permissions = tenant.get("settings", {}).get("permissions", {
            "canCreateUsers": True,
            "canDeleteUsers": tenant.get("status") == "active",
            "canManageRoles": True,
            "canAccessAnalytics": tenant.get("status") == "active",
            "canExportData": tenant.get("status") == "active",
            "canViewAuditLogs": tenant.get("status") == "active",
            "canManageIntegrations": tenant.get("status") == "active",
            "canManageProjects": True,
            "canConfigureSettings": tenant.get("status") == "active",
            "maxStorageGB": 100,
            "maxAPICallsPerMonth": 50000,
            "maxConcurrentUsers": 100
        })
        
        return {"permissions": permissions}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to get permissions for tenant {tenant_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get tenant permissions")


@router.put("/{tenant_id}/permissions", status_code=status.HTTP_200_OK)
@require_role("super_admin")
async def update_tenant_permissions(tenant_id: str, payload: TenantPermissionsRequest, request: Request):
    """
    Update permissions for a specific tenant.
    """
    try:
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]
        
        # Validate ObjectId format
        try:
            obj_id = ObjectId(tenant_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid tenant ID format")
        
        # Check if tenant exists
        existing = await tenants_col.find_one({"_id": obj_id})
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
        
        # Update permissions in tenant settings
        permissions = payload.dict()
        
        result = await tenants_col.update_one(
            {"_id": obj_id},
            {
                "$set": {
                    "settings.permissions": permissions,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No changes were made")
        
        return {
            "success": True,
            "message": "Permissions updated successfully",
            "permissions": permissions
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to update permissions for tenant {tenant_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update tenant permissions")
