"""Access request API routes for user signup."""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, status, Query, Path
from firebase_admin import auth
from pydantic import BaseModel
from datetime import datetime
import logging
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..database.mongodb import mongodb

router = APIRouter(prefix="/api/v1", tags=["access"])

logger = logging.getLogger(__name__)


# Request models
class AccessRequestModel(BaseModel):
    uid: str
    email: str
    name: str
    requested_role: str


class ApprovalModel(BaseModel):
    role: str
    tenant_id: str


@router.post("/requests/access", status_code=status.HTTP_201_CREATED)
async def request_access(request_data: AccessRequestModel):
    """
    Create a new access request after Firebase Authentication signup.
    
    Args:
        request_data: User request data containing uid, email, name, and requested_role
        
    Returns:
        Success message with 201 status code
    """
    try:
        # Get MongoDB database instance
        db: AsyncIOMotorDatabase = mongodb.get_database()
        
        # Create user document with required fields
        user_doc = {
            "uid": request_data.uid,
            "email": request_data.email,
            "name": request_data.name,
            "role": None,
            "status": "pending",
            "tenant_id": None,
            "created_at": datetime.utcnow().isoformat() + 'Z',
            "requested_role": request_data.requested_role
        }
        
        # Insert document into users collection
        result = await db.users.insert_one(user_doc)
        
        # Log the created document ID
        logger.info(f"Created access request with ID: {result.inserted_id}")
        
        return {
            "message": "Access request submitted successfully",
            "uid": request_data.uid
        }
            
    except Exception as e:
        logger.error(f"Failed to create access request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create access request: {str(e)}"
        )


@router.get("/requests/pending", status_code=status.HTTP_200_OK)
async def get_pending_requests(
    email: Optional[str] = Query(None, description="Filter by user email"),
    requested_role: Optional[str] = Query(None, description="Filter by requested role")
) -> Dict[str, Any]:
    """
    Get all pending access requests with optional filtering.
    
    Args:
        email: Optional filter by user email
        requested_role: Optional filter by requested role
        
    Returns:
        List of pending user requests with their details
    """
    try:
        # Get MongoDB database instance
        db: AsyncIOMotorDatabase = mongodb.get_database()
        
        # Build query filter with status="pending"
        query_filter = {"status": "pending"}
        
        # Add optional filters if provided
        if email:
            query_filter["email"] = email
            
        if requested_role:
            query_filter["requested_role"] = requested_role
            
        # Execute query
        cursor = db.users.find(query_filter).sort("created_at", -1)
        pending_requests = await cursor.to_list(length=100)  # Limit to 100 results
        
        # Format response with only required fields
        result = []
        for request in pending_requests:
            # Convert MongoDB _id to string if present
            if "_id" in request:
                request["_id"] = str(request["_id"])
                
            # Include only required fields
            result.append({
                "uid": request.get("uid"),
                "name": request.get("name"),
                "email": request.get("email"),
                "requested_role": request.get("requested_role"),
                "created_at": request.get("created_at")
            })
        
        return {
            "data": result,
            "count": len(result),
            "message": "Pending requests retrieved successfully"
        }
            
    except Exception as e:
        logger.error(f"Failed to get pending requests: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get pending requests: {str(e)}"
        )


@router.get("/requests/all", status_code=status.HTTP_200_OK)
async def get_all_access_requests(
    email: Optional[str] = Query(None, description="Filter by user email"),
    requested_role: Optional[str] = Query(None, description="Filter by requested role"),
    status: Optional[str] = Query(None, description="Filter by status (pending, active, rejected)")
) -> Dict[str, Any]:
    """
    Get all access requests (pending, approved, rejected) with optional filtering.
    
    Args:
        email: Optional filter by user email
        requested_role: Optional filter by requested role
        status: Optional filter by status
        
    Returns:
        List of all user requests with their details and status
    """
    try:
        # Get MongoDB database instance
        db: AsyncIOMotorDatabase = mongodb.get_database()
        
        # Build query filter for users who have requested access
        query_filter = {}
        
        # Add optional filters if provided
        if email:
            query_filter["email"] = email
            
        if requested_role:
            query_filter["requested_role"] = requested_role
            
        if status:
            query_filter["status"] = status
            
        # Execute query
        cursor = db.users.find(query_filter).sort("created_at", -1)
        access_requests = await cursor.to_list(length=100)  # Limit to 100 results
        
        # Format response with all fields needed for the UI
        result = []
        for request in access_requests:
            # Convert MongoDB _id to string if present
            if "_id" in request:
                request["_id"] = str(request["_id"])
                
            # Include all relevant fields
            result.append({
                "uid": request.get("uid"),
                "name": request.get("name"),
                "email": request.get("email"),
                "requested_role": request.get("requested_role"),
                "role": request.get("role"),
                "status": request.get("status"),
                "created_at": request.get("created_at"),
                "approved_at": request.get("approved_at"),
                "approved_by": request.get("approved_by"),
                "rejected_at": request.get("rejected_at"),
                "rejected_by": request.get("rejected_by")
            })
        
        return {
            "data": result,
            "count": len(result),
            "message": "Access requests retrieved successfully"
        }
            
    except Exception as e:
        logger.error(f"Failed to get access requests: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get access requests: {str(e)}"
        )


@router.post("/requests/{uid}/approve", status_code=status.HTTP_200_OK)
async def approve_access_request(
    uid: str = Path(..., description="Firebase user ID"),
    approval_data: ApprovalModel = None
) -> Dict[str, Any]:
    """
    Approve a user access request.
    
    Args:
        uid: Firebase user ID
        approval_data: Approval data containing role and tenant_id
        
    Returns:
        Success message
    """
    try:
        # Get MongoDB database instance
        db: AsyncIOMotorDatabase = mongodb.get_database()
        
        # Find the user document
        user = await db.users.find_one({"uid": uid})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Update user document in MongoDB
        update_data = {
            "status": "active",
            "role": approval_data.role,
            "tenant_id": approval_data.tenant_id,
            "approved_at": datetime.utcnow().isoformat() + 'Z'
        }
        
        # Update the document
        result = await db.users.update_one(
            {"uid": uid},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            logger.warning(f"No document was modified when approving user {uid}")
        
        # Set Firebase Auth custom claims
        try:
            custom_claims = {
                "role": approval_data.role,
                "approved": True,
                "tenant_id": approval_data.tenant_id
            }
            
            auth.set_custom_user_claims(uid, custom_claims)
            logger.info(f"Set custom claims for user {uid}: {custom_claims}")
            
        except Exception as firebase_err:
            logger.error(f"Failed to set Firebase custom claims: {firebase_err}")
            # Continue even if Firebase update fails - we'll just log it
        
        return {
            "message": "User access request approved successfully",
            "uid": uid
        }
        
    except HTTPException as e:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Failed to approve access request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to approve access request: {str(e)}"
        )


@router.post("/requests/{uid}/reject", status_code=status.HTTP_200_OK)
async def reject_access_request(
    uid: str = Path(..., description="Firebase user ID")
) -> Dict[str, Any]:
    """
    Reject a user access request.
    
    Args:
        uid: Firebase user ID
        
    Returns:
        Success message
    """
    try:
        # Get MongoDB database instance
        db: AsyncIOMotorDatabase = mongodb.get_database()
        
        # Find the user document
        user = await db.users.find_one({"uid": uid})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Update user document in MongoDB
        update_data = {
            "status": "rejected",
            "rejected_at": datetime.utcnow().isoformat() + 'Z'
        }
        
        # Update the document
        result = await db.users.update_one(
            {"uid": uid},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            logger.warning(f"No document was modified when rejecting user {uid}")
        
        # Disable Firebase Auth user (optional)
        try:
            auth.update_user(
                uid,
                disabled=True
            )
            logger.info(f"Disabled Firebase user {uid}")
            
        except Exception as firebase_err:
            logger.error(f"Failed to disable Firebase user: {firebase_err}")
            # Continue even if Firebase update fails - we'll just log it
        
        return {
            "message": "User access request rejected successfully",
            "uid": uid
        }
        
    except HTTPException as e:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Failed to reject access request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reject access request: {str(e)}"
        )
