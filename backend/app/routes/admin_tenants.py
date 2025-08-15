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
from firebase_admin import auth as fb_auth

from ..middleware.auth_middleware import get_current_user, require_role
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
    initial_admin_email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    initial_admin_name: Optional[str] = None
    # Legacy support: allow URL, but frontend will now upload image
    logo_url: Optional[str] = None
    # New: allow base64-encoded image and its mime type. Small logos only.
    logo_base64: Optional[str] = None
    logo_mime_type: Optional[str] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
@require_role("super_admin")  # Only super admins can create tenants
async def create_tenant(payload: TenantCreateRequest, request: Request):
    """
    Create a new tenant and provision its database.

    Steps:
    - Insert/ensure tenant metadata in master DB
    - Clone master template to tenant DB (idempotent)
    - Create/ensure initial admin user and set Firebase claims (unless SKIP_AUTH)
    - Upsert user in tenant DB users collection
    - Return onboarding URL
    """
    try:
        # Validate and normalize slug
        slug = payload.slug.lower()
        name = payload.name.strip()
        email = str(payload.initial_admin_email).lower()

        # Master DB and tenants collection
        master_db = tenant_router.get_master_db()
        tenants_col = master_db["tenants"]

        # Compute db name and onboarding URLs (prod and local)
        db_name = f"{slug}_qualix"

        prod_domain = os.getenv("PROD_BASE_DOMAIN", "qualix.com")
        local_domain = os.getenv("LOCAL_BASE_DOMAIN", "qualix.local")
        frontend_port = os.getenv("FRONTEND_PORT", "3000")
        local_protocol = os.getenv("FRONTEND_PROTOCOL", "http")

        onboarding_url = f"https://{slug}.{prod_domain}"
        onboarding_url_local = f"{local_protocol}://{slug}.{local_domain}:{frontend_port}"

        # Prepare optional logo subdocument
        logo_subdoc: Optional[Dict[str, Any]] = None
        if payload.logo_base64:
            logo_subdoc = {
                "mime": payload.logo_mime_type or "image/png",
                "data_base64": payload.logo_base64,
            }

        # Find existing tenant by slug
        existing = await tenants_col.find_one({"slug": slug})
        if existing:
            tenant_id = str(existing.get("_id"))
            # Optionally update name if changed
            if existing.get("name") != name:
                await tenants_col.update_one({"_id": existing["_id"]}, {"$set": {"name": name, "updated_at": datetime.utcnow()}})
            # Optionally update logo_url if provided
            updates: Dict[str, Any] = {"updated_at": datetime.utcnow()}
            if payload.logo_url and existing.get("logo_url") != payload.logo_url:
                updates["logo_url"] = payload.logo_url
            if logo_subdoc is not None:
                updates["logo"] = logo_subdoc
            if len(updates) > 1:  # more than just updated_at
                await tenants_col.update_one({"_id": existing["_id"]}, {"$set": updates})
        else:
            # Insert new tenant metadata
            tenant_doc = {
                "name": name,
                "slug": slug,
                "db_name": db_name,
                "status": "active",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "settings": {},
                "logo_url": payload.logo_url,
                "logo": logo_subdoc,
            }
            result = await tenants_col.insert_one(tenant_doc)
            tenant_id = str(result.inserted_id)

        # Provision tenant DB (idempotent)
        provision_summary = await clone_master_to_tenant(slug=slug, db_name=db_name)

        # Setup initial admin user
        tenant_db = tenant_router.get_tenant_db(db_name)
        users_col = tenant_db["users"]

        skip_auth = os.getenv("SKIP_AUTH", "false").lower() == "true"
        uid: Optional[str] = None

        if not skip_auth:
            try:
                try:
                    user = fb_auth.get_user_by_email(email)
                    uid = user.uid
                except fb_auth.UserNotFoundError:
                    user = fb_auth.create_user(
                        email=email,
                        email_verified=False,
                        disabled=False,
                        password=payload.password,
                        display_name=payload.initial_admin_name or None,
                    )
                    uid = user.uid

                # If user already existed, update their password and display name
                if uid and user:
                    try:
                        fb_auth.update_user(
                            uid,
                            password=payload.password,
                            display_name=payload.initial_admin_name or user.display_name,
                        )
                    except Exception:
                        # Non-fatal; continue
                        pass

                # Set custom claims, including require_password_change flag
                claims = {
                    "tenant_id": tenant_id,
                    "role": "tenant_admin",
                    "approved": True,
                    "require_password_change": True,
                }
                fb_auth.set_custom_user_claims(uid, claims)
            except Exception as e:
                logger.error(f"Firebase user setup failed for {email}: {e}")
                # Do not fail entire provisioning on auth error
        else:
            logger.info(
                "SKIP_AUTH=true: Skipping Firebase Auth user creation for %s. "
                "User will not appear in Firebase Authentication.",
                email,
            )
            uid = f"dev-{email}"

        # Upsert user in tenant DB
        now = datetime.utcnow()
        await users_col.update_one(
            {"email": email},
            {
                "$setOnInsert": {"uid": uid, "created_at": now},
                "$set": {
                    "email": email,
                    "role": "tenant_admin",
                    "approved": True,
                    "tenant_id": tenant_id,
                    "updated_at": now,
                },
            },
            upsert=True,
        )

        response = {
            "success": True,
            "tenant": {
                "id": tenant_id,
                "name": name,
                "slug": slug,
                "db_name": db_name,
                "onboarding_url": onboarding_url,
                "onboarding_url_local": onboarding_url_local,
            },
            "provisioning": provision_summary,
        }
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=response)

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Tenant creation failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Tenant creation failed")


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
            })

        return {"tenants": items}
    except Exception as e:
        logger.exception(f"Failed to list tenants: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to list tenants")
