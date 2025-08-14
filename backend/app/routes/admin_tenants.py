"""
Admin tenant management routes for Qualix.

Provides a Super Admin endpoint to create tenants, provision tenant databases,
and set up initial admin user with Firebase claims.
"""
from typing import Dict, Any, Optional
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


class TenantCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: str = Field(..., min_length=2, max_length=50, pattern=r"^[a-z0-9-]+$")
    initial_admin_email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    initial_admin_name: Optional[str] = None
    logo_url: Optional[str] = None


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

        # Find existing tenant by slug
        existing = await tenants_col.find_one({"slug": slug})
        if existing:
            tenant_id = str(existing.get("_id"))
            # Optionally update name if changed
            if existing.get("name") != name:
                await tenants_col.update_one({"_id": existing["_id"]}, {"$set": {"name": name, "updated_at": datetime.utcnow()}})
            # Optionally update logo_url if provided
            if payload.logo_url and existing.get("logo_url") != payload.logo_url:
                await tenants_col.update_one({"_id": existing["_id"]}, {"$set": {"logo_url": payload.logo_url, "updated_at": datetime.utcnow()}})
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
