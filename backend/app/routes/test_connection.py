"""Test MongoDB connection endpoint."""

from fastapi import APIRouter
from ..database.mongodb import get_database

router = APIRouter(prefix="/api/v1/test", tags=["test"])

@router.get("/mongo-connection")
async def test_mongo_connection():
    """Test MongoDB connection and list collections."""
    try:
        db = await get_database()
        collections = await db.list_collection_names()
        
        # Get sample counts
        stats = {}
        for collection in collections:
            count = await db[collection].count_documents({})
            stats[collection] = count
        
        return {
            "status": "connected",
            "database": "qualix",
            "collections": collections,
            "document_counts": stats
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }