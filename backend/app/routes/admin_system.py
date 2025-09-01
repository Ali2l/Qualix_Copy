"""
Admin routes for Qualix platform.

This module provides administrative endpoints for development and testing,
including database seeding and system health checks.
"""

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import JSONResponse
from typing import Dict, Any
import logging
import datetime
import httpx
import asyncio

# from ..services.seed_service import SeedService  # Disabled - Firestore seeding not needed
from ..middleware.auth_middleware import get_current_user, require_role
from ..db.tenant_router import get_master_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin/system", tags=["system"])


# @router.post("/seed-database", response_model=Dict[str, Any])
# @require_role(["super_admin", "tenant_admin"])
# async def seed_database(request: Request):  # DISABLED - Firestore seeding not needed
#     """
#     Seed Firestore database with dummy data for development.
#     
#     This endpoint creates sample data in all collections to help with
#     development and testing. It's intended for development use only.
#     
#     Returns:
#         Dictionary with seeding results and collection statistics
#         
#     Raises:
#         HTTPException: If seeding fails or user lacks permissions
#     """
#     # DISABLED - Firestore seeding not needed, using MongoDB instead
    return {"message": "Firestore seeding disabled - using MongoDB instead"}
            
    except HTTPException:
        # Re-raise HTTP exceptions (auth/permission errors)
        raise
    except Exception as e:
        logger.error(f"Database seeding failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database seeding failed: {str(e)}"
        )


# @router.get("/database-stats", response_model=Dict[str, Any])
# @require_role(["super_admin", "tenant_admin"])
# async def get_database_stats(request: Request):  # DISABLED - Firestore stats not needed
    """
    Get database collection statistics.
    
    Returns document counts for all collections and basic health information.
    
    Returns:
        Dictionary with collection statistics and database health info
        
    Raises:
        HTTPException: If user lacks permissions or operation fails
    """
    try:
        # Get current user (authentication required)
        user = get_current_user(request)
        logger.info(f"Database stats requested by user: {user.get('uid')}")
        
#         # Get collection statistics
#         seed_service = SeedService()
#         stats = await seed_service.get_collection_stats()
#         
#         # Check which collections exist
#         collections_status = {}
#         for collection_name in stats.keys():
#             collections_status[collection_name] = await seed_service.check_collection_exists(collection_name)
#         
#         response_data = {
#             "collection_stats": stats,
#             "collections_exist": collections_status,
#             "total_documents": sum(stats.values()),
#             "requested_by": user.get("uid"),
#             "tenant_id": user.get("tenant_id")
#         }
#         
#         return JSONResponse(
#             status_code=status.HTTP_200_OK,
#             content=response_data
#         )
        # DISABLED - Firestore stats not needed, using MongoDB instead
        return {"message": "Firestore database stats disabled - using MongoDB instead"}
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth errors)
        raise
    except Exception as e:
        logger.error(f"Failed to get database stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database statistics: {str(e)}"
        )


# @router.post("/seed/{collection_name}", response_model=Dict[str, Any])
# @require_role(["super_admin", "tenant_admin"])
# async def seed_single_collection(collection_name: str, request: Request):  # DISABLED - Firestore seeding not needed
#     """
#     Seed a single Firestore collection with dummy data.
#     
#     Args:
#         collection_name: Name of the collection to seed
#         
#     Returns:
#         Dictionary with seeding result for the specified collection
#         
#     Raises:
#         HTTPException: If collection name is invalid or seeding fails
#     """
#     # DISABLED - Firestore seeding not needed, using MongoDB instead
    return {"message": f"Firestore collection '{collection_name}' seeding disabled - using MongoDB instead"}


@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """
    Check system health status.
    
    Returns status of MongoDB, Redis, Ollama, and current server time.
    No authentication required for this endpoint.
    
    Returns:
        Dictionary with health status of each component
    """
    current_time = datetime.datetime.utcnow().isoformat() + "Z"
    health_status = {
        "mongo": "down",
        "redis": "down",
        "ollama": "down",
        "time": current_time
    }
    
    # Check MongoDB connection (master DB)
    try:
        master_db = await get_master_db()
        # Ping via database command
        await master_db.command('ping')
        health_status["mongo"] = "ok"
    except Exception:
        health_status["mongo"] = "down"
    
    # Check Redis connection - Not implemented in this version of Qualix
    # Redis status will remain "down"
    
    # Check Ollama connection (assuming it's running on localhost:11434)
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get("http://localhost:11434/api/health", timeout=2.0)
            if response.status_code == 200:
                health_status["ollama"] = "ok"
    except Exception:
        health_status["ollama"] = "down"
    
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=health_status
    )