"""Simple test API routes."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/test", tags=["test"])


@router.get("/ping")
async def ping():
    """Simple ping endpoint."""
    return {"message": "pong", "status": "ok"}


@router.get("/firebase-test")
async def firebase_test():
    """Test Firebase connection without complex queries."""
    try:
        from firebase_admin import firestore
        db = firestore.client()
        
        # Simple test - just get one document
        projects_ref = db.collection("projects")
        docs = list(projects_ref.limit(1).stream())
        
        return {
            "message": "Firebase connection successful",
            "documents_found": len(docs),
            "status": "ok"
        }
    except Exception as e:
        return {
            "message": f"Firebase connection failed: {str(e)}",
            "status": "error"
        }