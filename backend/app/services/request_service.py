"""Request management service."""

from typing import List, Optional, Dict, Any
from datetime import datetime
from firebase_admin import firestore
from fastapi import HTTPException, status


class RequestService:
    """Service for request management operations."""
    
    def __init__(self):
        """Initialize the request service."""
        self.db = firestore.client()
        self.collection_name = "requests"
    
    async def list_requests(
        self, 
        tenant_id: str,
        status_filter: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        List requests with filtering and pagination.
        
        Args:
            tenant_id: Tenant ID for filtering
            status_filter: Optional status filter (pending, approved, rejected)
            limit: Maximum number of requests to return
            offset: Number of requests to skip
            
        Returns:
            List of request data
        """
        try:
            # Start building the query with tenant isolation
            query = self.db.collection(self.collection_name).where("tenant_id", "==", tenant_id)
            
            # Add status filter if provided
            if status_filter:
                query = query.where("status", "==", status_filter)
            
            # Apply sorting and pagination
            query = query.order_by("created_at", direction=firestore.Query.DESCENDING)
            
            if offset > 0:
                query = query.offset(offset)
            query = query.limit(limit)
            
            # Execute the query
            docs = query.stream()
            requests = []
            
            for doc in docs:
                request_data = doc.to_dict()
                request_data["id"] = doc.id
                requests.append(request_data)
            
            return requests
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list requests: {str(e)}"
            )
    
    async def get_request_counts(self, tenant_id: str) -> Dict[str, int]:
        """Get request counts by status."""
        try:
            # Get all requests for the tenant
            query = self.db.collection(self.collection_name).where("tenant_id", "==", tenant_id)
            docs = list(query.stream())
            
            counts = {
                "all": len(docs),
                "pending": 0,
                "approved": 0,
                "rejected": 0
            }
            
            for doc in docs:
                request_data = doc.to_dict()
                status = request_data.get("status", "pending")
                if status in counts:
                    counts[status] += 1
            
            return counts
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get request counts: {str(e)}"
            )
    
    async def update_request_status(
        self, 
        request_id: str, 
        new_status: str, 
        tenant_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Update request status (approve/reject)."""
        try:
            # Verify request exists and belongs to tenant
            doc_ref = self.db.collection(self.collection_name).document(request_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                return None
            
            request_data = doc.to_dict()
            
            # Enforce tenant isolation
            if request_data.get("tenant_id") != tenant_id:
                return None
            
            # Update the request
            update_data = {
                "status": new_status,
                "updated_at": datetime.utcnow().isoformat() + 'Z',
                "updated_by": user_id
            }
            
            doc_ref.update(update_data)
            
            # Return updated request
            updated_doc = doc_ref.get()
            updated_data = updated_doc.to_dict()
            updated_data["id"] = updated_doc.id
            
            return updated_data
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update request: {str(e)}"
            )