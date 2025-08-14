import copy
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
import pytest

# Import the router under test
from app.routes.access_requests_api import router as access_router


class FakeResult:
    def __init__(self, inserted_id=None, modified_count=0, deleted_count=0):
        self.inserted_id = inserted_id
        self.modified_count = modified_count
        self.deleted_count = deleted_count


class FakeCursor:
    def __init__(self, docs: List[Dict[str, Any]]):
        self._docs = docs
        self._sort_key = None
        self._sort_dir = 1

    def sort(self, key: str, direction: int):
        self._sort_key = key
        self._sort_dir = direction
        return self

    async def to_list(self, length: Optional[int] = None):
        docs = copy.deepcopy(self._docs)
        if self._sort_key is not None:
            docs.sort(key=lambda d: d.get(self._sort_key), reverse=self._sort_dir == -1)
        if length is not None:
            docs = docs[:length]
        return docs


class FakeCollection:
    def __init__(self):
        self._docs: List[Dict[str, Any]] = []

    async def insert_one(self, doc: Dict[str, Any]) -> FakeResult:
        self._docs.append(copy.deepcopy(doc))
        return FakeResult(inserted_id=doc.get("_id") or doc.get("uid"))

    async def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for d in self._docs:
            match = True
            for k, v in query.items():
                if d.get(k) != v:
                    match = False
                    break
            if match:
                return copy.deepcopy(d)
        return None

    async def update_one(self, query: Dict[str, Any], update: Dict[str, Any]) -> FakeResult:
        set_data = update.get("$set", {})
        for i, d in enumerate(self._docs):
            match = True
            for k, v in query.items():
                if d.get(k) != v:
                    match = False
                    break
            if match:
                self._docs[i] = {**d, **set_data}
                return FakeResult(modified_count=1)
        return FakeResult(modified_count=0)

    async def delete_one(self, query: Dict[str, Any]) -> FakeResult:
        for i, d in enumerate(self._docs):
            match = True
            for k, v in query.items():
                if d.get(k) != v:
                    match = False
                    break
            if match:
                self._docs.pop(i)
                return FakeResult(deleted_count=1)
        return FakeResult(deleted_count=0)

    def find(self, query: Dict[str, Any]):
        result = []
        for d in self._docs:
            ok = True
            for k, v in query.items():
                if d.get(k) != v:
                    ok = False
                    break
            if ok:
                result.append(copy.deepcopy(d))
        return FakeCursor(result)


class FakeDB:
    def __init__(self):
        self._collections = {"users": FakeCollection()}

    def __getitem__(self, name: str) -> FakeCollection:
        return self._collections[name]

    def __getattr__(self, name: str) -> Any:
        if name in self._collections:
            return self._collections[name]
        raise AttributeError(name)


@pytest.fixture()
def test_app():
    app = FastAPI()
    fake_db = FakeDB()

    @app.middleware("http")
    async def inject_fake_db(request: Request, call_next):
        request.state.db = fake_db
        request.state.tenant_info = {"tenant_id": "tenant-001"}
        # Simulate an authenticated tenant_admin for role-protected endpoints
        request.state.user = {
            "uid": "tenant-admin-001",
            "email": "admin@example.com",
            "role": "tenant_admin",
            "tenant_id": "tenant-001",
            "approved": True,
        }
        return await call_next(request)

    # Mount only the router under test
    app.include_router(access_router)

    return app, fake_db


@pytest.fixture()
def client(test_app):
    app, _ = test_app
    return TestClient(app)


def test_request_access_creates_user(client, test_app):
    app, fake_db = test_app

    payload = {
        "uid": "u1",
        "email": "john@example.com",
        "name": "John",
        "requested_role": "member",
    }

    resp = client.post("/api/v1/requests/access", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["uid"] == "u1"

    # Verify a doc was inserted
    users = fake_db._collections["users"]._docs
    assert any(d.get("uid") == "u1" for d in users)


def test_get_pending_requests_filters(client, test_app):
    app, fake_db = test_app

    # Seed
    fake_db._collections["users"]._docs.extend(
        [
            {
                "uid": "u1",
                "email": "a@example.com",
                "name": "A",
                "requested_role": "member",
                "status": "pending",
                "created_at": "2024-01-01T00:00:00Z",
            },
            {
                "uid": "u2",
                "email": "b@example.com",
                "name": "B",
                "requested_role": "admin",
                "status": "pending",
                "created_at": "2024-01-02T00:00:00Z",
            },
        ]
    )

    resp = client.get("/api/v1/requests/pending", params={"email": "a@example.com"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] == 1
    assert data["data"][0]["uid"] == "u1"


def test_approve_access_request_updates_user_and_sets_claims(monkeypatch, client, test_app):
    app, fake_db = test_app

    # Seed user
    fake_db._collections["users"]._docs.append(
        {"uid": "u3", "email": "c@example.com", "name": "C", "status": "pending"}
    )

    calls = {"set_claims": []}

    # Mock Firebase
    def fake_set_custom_user_claims(uid, claims):
        calls["set_claims"].append((uid, claims))

    from firebase_admin import auth as fb_auth

    monkeypatch.setattr(fb_auth, "set_custom_user_claims", fake_set_custom_user_claims)

    resp = client.post(
        "/api/v1/requests/u3/approve",
        json={"role": "admin"},
    )
    assert resp.status_code == 200

    # User updated
    user = next(d for d in fake_db._collections["users"]._docs if d.get("uid") == "u3")
    assert user["status"] == "active"
    assert user["role"] == "admin"

    # Claims set
    assert calls["set_claims"]
    uid, claims = calls["set_claims"][0]
    assert uid == "u3"
    assert claims["role"] == "admin"
    assert claims["tenant_id"] == "tenant-001"


def test_reject_access_request_updates_user_and_disables(monkeypatch, client, test_app):
    app, fake_db = test_app

    # Seed user
    fake_db._collections["users"]._docs.append(
        {"uid": "u4", "email": "d@example.com", "name": "D", "status": "pending"}
    )

    calls = {"disabled": []}

    def fake_update_user(uid, disabled=False):
        calls["disabled"].append((uid, disabled))
        return None

    from firebase_admin import auth as fb_auth

    monkeypatch.setattr(fb_auth, "update_user", fake_update_user)

    resp = client.post("/api/v1/requests/u4/reject")
    assert resp.status_code == 200

    user = next(d for d in fake_db._collections["users"]._docs if d.get("uid") == "u4")
    assert user["status"] == "rejected"

    assert calls["disabled"]
    uid, disabled = calls["disabled"][0]
    assert uid == "u4"
    assert disabled is True
