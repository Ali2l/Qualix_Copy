"""Test MongoDB connection endpoint."""

import logging
from fastapi import APIRouter, Request
from app.db.tenant_router import tenant_router

router = APIRouter(prefix="/api/v1/test", tags=["test"])
logger = logging.getLogger(__name__)

@router.get("/mongo-connection")
async def test_mongo_connection(request: Request):
    """Test MongoDB connection and list collections for the tenant DB."""
    try:
        # Get tenant-specific MongoDB database via centralized tenant router
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_slug = request.state.tenant_info.get("slug") if hasattr(request.state, "tenant_info") else None
        logger.info(f"[TestConnection] tenant={tenant_slug} db={getattr(db, 'name', '?')}")

        collections = await db.list_collection_names()
        
        # Get sample counts
        stats = {}
        for collection in collections:
            count = await db[collection].count_documents({})
            stats[collection] = count
        
        return {
            "status": "connected",
            "database": db.name,
            "collections": collections,
            "document_counts": stats
        }
    except Exception as e:
        logger.error(f"[TestConnection] error: {e}")
        return {
            "status": "error",
            "error": str(e)
        }