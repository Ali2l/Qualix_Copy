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

from ..services.seed_service import SeedService
from ..middleware.auth_middleware import get_current_user
from ..database.mongodb import mongodb

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/seed-database", response_model=Dict[str, Any])
async def seed_database(request: Request):
    """
    Seed Firestore database with dummy data for development.
    
    This endpoint creates sample data in all collections to help with
    development and testing. It's intended for development use only.
    
    Returns:
        Dictionary with seeding results and collection statistics
        
    Raises:
        HTTPException: If seeding fails or user lacks permissions
    """
    try:
        # Get current user (authentication required)
        user = get_current_user(request)
        user_role = user.get("role", "viewer")
        
        # Only allow super_admin or tenant_admin to seed database
        if user_role not in ["super_admin", "tenant_admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions. Admin role required for database seeding."
            )
        
        logger.info(f"Database seeding initiated by user: {user.get('uid')}")
        
        # Create seed service and seed all collections
        seed_service = SeedService()
        results = await seed_service.seed_all_collections()
        
        # Get collection statistics
        stats = await seed_service.get_collection_stats()
        
        # Count successful operations
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        response_data = {
            "success": success_count == total_count,
            "message": f"Database seeding completed: {success_count}/{total_count} collections seeded",
            "results": results,
            "collection_stats": stats,
            "seeded_by": user.get("uid"),
            "tenant_id": user.get("tenant_id")
        }
        
        if success_count == total_count:
            logger.info("Database seeding completed successfully")
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content=response_data
            )
        else:
            logger.warning(f"Database seeding partially failed: {success_count}/{total_count}")
            return JSONResponse(
                status_code=status.HTTP_207_MULTI_STATUS,
                content=response_data
            )
            
    except HTTPException:
        # Re-raise HTTP exceptions (auth/permission errors)
        raise
    except Exception as e:
        logger.error(f"Database seeding failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database seeding failed: {str(e)}"
        )


@router.get("/database-stats", response_model=Dict[str, Any])
async def get_database_stats(request: Request):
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
        user_role = user.get("role", "viewer")
        
        # Allow all authenticated users to view stats
        logger.info(f"Database stats requested by user: {user.get('uid')}")
        
        # Get collection statistics
        seed_service = SeedService()
        stats = await seed_service.get_collection_stats()
        
        # Check which collections exist
        collections_status = {}
        for collection_name in stats.keys():
            collections_status[collection_name] = await seed_service.check_collection_exists(collection_name)
        
        response_data = {
            "collection_stats": stats,
            "collections_exist": collections_status,
            "total_documents": sum(stats.values()),
            "requested_by": user.get("uid"),
            "tenant_id": user.get("tenant_id")
        }
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=response_data
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth errors)
        raise
    except Exception as e:
        logger.error(f"Failed to get database stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database statistics: {str(e)}"
        )


@router.post("/seed-collection/{collection_name}", response_model=Dict[str, Any])
async def seed_single_collection(collection_name: str, request: Request):
    """
    Seed a single Firestore collection with dummy data.
    
    Args:
        collection_name: Name of the collection to seed
        
    Returns:
        Dictionary with seeding result for the specified collection
        
    Raises:
        HTTPException: If collection name is invalid or seeding fails
    """
    try:
        # Get current user (authentication required)
        user = get_current_user(request)
        user_role = user.get("role", "viewer")
        
        # Only allow super_admin or tenant_admin to seed database
        if user_role not in ["super_admin", "tenant_admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions. Admin role required for database seeding."
            )
        
        # Validate collection name
        valid_collections = ["tenants", "users", "projects", "user-stories", "test-cases"]
        if collection_name not in valid_collections:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid collection name. Valid options: {', '.join(valid_collections)}"
            )
        
        logger.info(f"Single collection seeding initiated by user: {user.get('uid')} for collection: {collection_name}")
        
        # Create seed service
        seed_service = SeedService()
        
        # Seed the specific collection
        success = False
        if collection_name == "tenants":
            success = await seed_service.seed_tenant()
        elif collection_name == "users":
            success = await seed_service.seed_user()
        elif collection_name == "projects":
            success = await seed_service.seed_project()
        elif collection_name == "user-stories":
            success = await seed_service.seed_user_story()
        elif collection_name == "test-cases":
            success = await seed_service.seed_test_case()
        
        # Get updated stats for the collection
        stats = await seed_service.get_collection_stats()
        
        response_data = {
            "success": success,
            "message": f"Collection '{collection_name}' seeding {'completed' if success else 'failed'}",
            "collection": collection_name,
            "document_count": stats.get(collection_name, 0),
            "seeded_by": user.get("uid"),
            "tenant_id": user.get("tenant_id")
        }
        
        status_code = status.HTTP_200_OK if success else status.HTTP_500_INTERNAL_SERVER_ERROR
        
        return JSONResponse(
            status_code=status_code,
            content=response_data
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (auth/permission errors)
        raise
    except Exception as e:
        logger.error(f"Single collection seeding failed for {collection_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to seed collection '{collection_name}': {str(e)}"
        )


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
    
    # Check MongoDB connection
    try:
        # Try to ping MongoDB
        if mongodb.client:
            await mongodb.client.admin.command('ping')
            health_status["mongo"] = "ok"
        else:
            # If client doesn't exist yet, try to connect
            try:
                await mongodb.connect()
                health_status["mongo"] = "ok"
            except Exception:
                health_status["mongo"] = "down"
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