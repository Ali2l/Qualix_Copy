"""Test MongoDB connection endpoint."""

from fastapi import APIRouter, Request
from ..db.tenant_router import get_tenant_db_from_request

router = APIRouter(prefix="/api/v1/test", tags=["test"])

@router.get("/mongo-connection")
async def test_mongo_connection(request: Request):
    """Test MongoDB connection and list collections for the tenant DB."""
    try:
        db = await get_tenant_db_from_request(request)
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
        return {
            "status": "error",
            "error": str(e)
        }