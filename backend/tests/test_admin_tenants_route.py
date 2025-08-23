import os
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import pytest
import sys
import types

# Test setup - Firebase will be mocked via fixtures


class StubTenantsCollection:
    def __init__(self):
        self.data = {}
        self.updated = None

    async def find_one(self, query):
        slug = query.get("slug")
        return self.data.get(slug)

    async def insert_one(self, doc):
        # Simulate insertion
        inserted_id = "507f1f77bcf86cd799439011"
        doc = {**doc, "_id": inserted_id}
        self.data[doc["slug"]] = doc

        class Result:
            def __init__(self, inserted_id):
                self.inserted_id = inserted_id
        return Result(inserted_id)

    async def update_one(self, query, update):
        _id = query.get("_id")
        # Find by _id
        for slug, doc in self.data.items():
            if doc.get("_id") == _id:
                if "$set" in update:
                    doc.update(update["$set"]) 
                self.updated = doc
                break


class StubUsersCollection:
    def __init__(self):
        self.upserts = []

    async def update_one(self, filter_query, update_doc, upsert=False):
        self.upserts.append({
            "filter": filter_query,
            "update": update_doc,
            "upsert": upsert,
        })
        class Result:
            matched_count = 0
            upserted_id = "user-upsert-1"
        return Result()


class StubDB:
    def __init__(self):
        self.tenants = StubTenantsCollection()
        self._users = StubUsersCollection()

    def __getitem__(self, name):
        if name == "tenants":
            return self.tenants
        if name == "users":
            return self._users
        # Other collections not needed for this test
        return object()


@pytest.fixture
def app_client():
    # Patch DB connect/disconnect before TestClient triggers startup
    with patch("app.db.tenant_router.tenant_router.connect", new=AsyncMock(return_value=None)):
        with patch("app.db.tenant_router.tenant_router.disconnect", new=AsyncMock(return_value=None)):
            # Stub firebase_admin and submodules before importing app
            fake_firebase = types.ModuleType("firebase_admin")
            fake_firebase._apps = [object()]  # mark as already initialized

            def _init_app(*args, **kwargs):
                return None

            fake_firebase.initialize_app = _init_app

            fake_auth = types.ModuleType("firebase_admin.auth")

            class InvalidIdTokenError(Exception):
                pass

            class ExpiredIdTokenError(Exception):
                pass

            class UserNotFoundError(Exception):
                pass

            def verify_id_token(token):
                return {"uid": "stub-uid", "email": "stub@example.com"}

            def get_user_by_email(email):
                raise UserNotFoundError()

            class _User:
                def __init__(self, uid="new-user"):
                    self.uid = uid

            def create_user(**kwargs):
                return _User()

            fake_auth.InvalidIdTokenError = InvalidIdTokenError
            fake_auth.ExpiredIdTokenError = ExpiredIdTokenError
            fake_auth.UserNotFoundError = UserNotFoundError
            fake_auth.verify_id_token = verify_id_token
            fake_auth.get_user_by_email = get_user_by_email
            fake_auth.create_user = create_user

            fake_credentials = types.ModuleType("firebase_admin.credentials")

            class Certificate:
                def __init__(self, *args, **kwargs):
                    pass

            class ApplicationDefault:
                def __init__(self, *args, **kwargs):
                    pass

            fake_credentials.Certificate = Certificate
            fake_credentials.ApplicationDefault = ApplicationDefault

            fake_firebase.auth = fake_auth
            fake_firebase.credentials = fake_credentials

            with patch.dict(sys.modules, {
                "firebase_admin": fake_firebase,
                "firebase_admin.auth": fake_auth,
                "firebase_admin.credentials": fake_credentials,
            }):
                from app.main import create_app
                app = create_app()
                return TestClient(app)


def test_create_tenant_happy_path(app_client):
    master_db = StubDB()
    tenant_db = StubDB()

    # Patch tenant router methods and provisioner
    with patch("app.db.tenant_router.tenant_router.connect", new=AsyncMock(return_value=None)):
        with patch("app.db.tenant_router.tenant_router.disconnect", new=AsyncMock(return_value=None)):
            with patch("app.db.tenant_router.tenant_router.get_master_db", return_value=master_db):
                with patch("app.db.tenant_router.tenant_router.get_tenant_db", return_value=tenant_db):
                    with patch("app.routes.admin_tenants.clone_master_to_tenant", new=AsyncMock(return_value={
                        "created_collections": ["projects", "users"],
                        "skipped_collections": [],
                        "copied_counts": {"projects": 0, "users": 0},
                        "indexes": {},
                    })):
                        payload = {
                            "name": "Acme Corp QA",
                            "slug": "acme",
                            "initial_admin_email": "admin@acme.com"
                        }
                        resp = app_client.post("/api/v1/admin/tenants/", json=payload)
                        assert resp.status_code == 201, resp.text
                        body = resp.json()
                        assert body["success"] is True
                        assert body["tenant"]["slug"] == "acme"
                        assert body["tenant"]["db_name"] == "acme_qualix"
                        # Verify user upsert attempted
                        assert len(tenant_db._users.upserts) == 1
                        upsert = tenant_db._users.upserts[0]
                        assert upsert["filter"]["email"] == "admin@acme.com"
                        assert upsert["update"]["$set"]["role"] == "tenant_admin"


def test_create_tenant_idempotent_update_name(app_client):
    master_db = StubDB()
    tenant_db = StubDB()
    # Pre-insert existing tenant
    # Simulate previous insert
    existing = {
        "_id": "507f1f77bcf86cd799439022",
        "name": "Old Name",
        "slug": "acme",
        "db_name": "acme_qualix",
        "status": "active"
    }
    master_db.tenants.data["acme"] = existing

    with patch("app.db.tenant_router.tenant_router.connect", new=AsyncMock(return_value=None)):
        with patch("app.db.tenant_router.tenant_router.disconnect", new=AsyncMock(return_value=None)):
            with patch("app.db.tenant_router.tenant_router.get_master_db", return_value=master_db):
                with patch("app.db.tenant_router.tenant_router.get_tenant_db", return_value=tenant_db):
                    with patch("app.routes.admin_tenants.clone_master_to_tenant", new=AsyncMock(return_value={
                        "created_collections": [],
                        "skipped_collections": ["projects", "users"],
                        "copied_counts": {"projects": 0, "users": 0},
                        "indexes": {},
                    })):
                        payload = {
                            "name": "Acme Corp QA",
                            "slug": "acme",
                            "initial_admin_email": "admin@acme.com"
                        }
                        resp = app_client.post("/api/v1/admin/tenants/", json=payload)
                        assert resp.status_code == 201, resp.text
                        body = resp.json()
                        assert body["tenant"]["slug"] == "acme"
                        # Ensure name updated in master
                        assert master_db.tenants.updated is not None
                        assert master_db.tenants.updated["name"] == "Acme Corp QA"

def test_create_tenant_requires_super_admin(app_client):
    # Test that admin endpoints require proper authentication
    # This will now use the mocked Firebase auth from fixtures
    with patch("app.middleware.auth_middleware.auth.verify_id_token") as mock_verify:
        # Mock a user with insufficient permissions (project_manager instead of super_admin)
        mock_verify.return_value = {
            "uid": "test-user-001",
            "email": "test@example.com",
            "role": "project_manager"
        }
        
        headers = {"Authorization": "Bearer valid-test-token"}
        payload = {
            "name": "Acme Corp QA",
            "slug": "acme",
            "initial_admin_email": "admin@acme.com"
        }
        resp = app_client.post("/api/v1/admin/tenants/", json=payload, headers=headers)
        assert resp.status_code == 403, resp.text
