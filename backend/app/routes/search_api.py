"""
Global Search API Routes
Provides universal search endpoints across multiple collections.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from typing import List, Dict, Any, Optional
from app.auth.dependencies import require_auth, require_roles
from app.services.mongodb_search_service import MongoDBSearchService
from app.db.tenant_router import get_tenant_db_from_request

router = APIRouter(prefix="/api/v1/search", tags=["search"])


@router.get("/")
async def global_search(
    request: Request,
    q: str = Query(..., min_length=2, max_length=100, description="Search query"),
    collections: Optional[str] = Query(None, description="Comma-separated list of collections to search"),
    limit: int = Query(50, ge=1, le=100, description="Maximum results per collection"),
    current_user: dict = Depends(require_auth)
) -> Dict[str, Any]:
    """
    Perform global search across multiple collections.
    
    **Query Parameters:**
    - **q**: Search query (minimum 2 characters)
    - **collections**: Optional comma-separated list of collections (user_stories, test_cases, users, projects)
    - **limit**: Maximum results per collection (1-100, default 50)
    
    **Returns:**
    - Search results grouped by collection type with metadata
    """
    try:
        # Get tenant database
        tenant_db = await get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        user_role = current_user.get("role", "viewer")
        
        # Parse collections filter
        collections_list = None
        if collections:
            collections_list = [c.strip() for c in collections.split(",") if c.strip()]
            
            # Validate collection names
            valid_collections = {"user_stories", "test_cases", "generated_test_cases", "projects", "users"}
            invalid_collections = set(collections_list) - valid_collections
            if invalid_collections:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid collections: {', '.join(invalid_collections)}"
                )
        
        # Initialize search service
        search_service = MongoDBSearchService(tenant_db)
        
        # Perform search
        results = await search_service.global_search(
            query=q,
            user_role=user_role,
            tenant_id=tenant_id,
            limit=limit,
            collections=collections_list
        )
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/suggestions")
async def search_suggestions(
    request: Request,
    q: str = Query(..., min_length=2, max_length=100, description="Search query for suggestions"),
    limit: int = Query(10, ge=1, le=20, description="Maximum number of suggestions"),
    current_user: dict = Depends(require_auth)
) -> List[Dict[str, Any]]:
    """
    Get search suggestions for autocomplete functionality.
    Optimized for speed with minimal data return.
    
    **Query Parameters:**
    - **q**: Search query (minimum 2 characters)
    - **limit**: Maximum number of suggestions (1-20, default 10)
    
    **Returns:**
    - List of search suggestions with minimal data for autocomplete
    """
    try:
        # Get tenant database
        tenant_db = await get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        user_role = current_user.get("role", "viewer")
        
        # Initialize search service
        search_service = MongoDBSearchService(tenant_db)
        
        # Get suggestions
        suggestions = await search_service.get_search_suggestions(
            query=q,
            user_role=user_role,
            tenant_id=tenant_id,
            limit=limit
        )
        
        return suggestions
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get suggestions: {str(e)}")


@router.get("/collections")
async def get_searchable_collections(
    current_user: dict = Depends(require_auth)
) -> Dict[str, Any]:
    """
    Get list of searchable collections based on user role.
    
    **Returns:**
    - Available collections and their metadata for the current user
    """
    try:
        user_role = current_user.get("role", "viewer")
        
        collections = {
            "user_stories": {
                "name": "User Stories",
                "description": "Product requirements and user stories",
                "icon": "file-text",
                "enabled": True
            },
            "test_cases": {
                "name": "Test Cases",
                "description": "Manual and automated test cases",
                "icon": "experiment",
                "enabled": True
            },
            "generated_test_cases": {
                "name": "AI Test Cases",
                "description": "AI-generated test cases",
                "icon": "robot",
                "enabled": user_role not in ["viewer"]
            },
            "projects": {
                "name": "Projects",
                "description": "Project and release information",
                "icon": "project",
                "enabled": True
            },
            "users": {
                "name": "Users",
                "description": "Team members and users",
                "icon": "user",
                "enabled": user_role in ["super_admin", "tenant_admin"]
            }
        }
        
        # Filter enabled collections
        enabled_collections = {k: v for k, v in collections.items() if v["enabled"]}
        
        return {
            "collections": enabled_collections,
            "user_role": user_role
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get collections: {str(e)}")


@router.get("/tenants")
@require_roles(["super_admin"])
async def search_tenants(
    q: str = Query(..., min_length=2, max_length=100, description="Search query for tenants"),
    limit: int = Query(20, ge=1, le=50, description="Maximum number of results"),
    current_user: dict = Depends(require_auth)
) -> List[Dict[str, Any]]:
    """
    Search tenants across the master database.
    Only available to super admins.
    
    **Query Parameters:**
    - **q**: Search query (minimum 2 characters)
    - **limit**: Maximum number of results (1-50, default 20)
    
    **Returns:**
    - List of matching tenants with basic information
    """
    try:
        from app.database.mongodb import get_tenant_db_manager
        
        db_manager = get_tenant_db_manager()
        master_db = db_manager.get_master_db()
        tenants_collection = master_db.tenants
        
        # Perform text search on tenants collection
        cursor = tenants_collection.aggregate([
            {
                "$match": {
                    "$text": {"$search": q}
                }
            },
            {
                "$addFields": {
                    "score": {"$meta": "textScore"},
                    "type": "tenant"
                }
            },
            {
                "$project": {
                    "_id": 1,
                    "name": 1,
                    "slug": 1,
                    "domain": 1,
                    "status": 1,
                    "created_at": 1,
                    "score": 1,
                    "type": 1
                }
            },
            {
                "$sort": {"score": {"$meta": "textScore"}}
            },
            {
                "$limit": limit
            }
        ])
        
        results = await cursor.to_list(length=limit)
        
        # Process results
        for result in results:
            result["id"] = str(result["_id"])
            result["route"] = f"/admin/tenants/{result['slug']}"
            result["title"] = result["name"]
            del result["_id"]
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tenant search failed: {str(e)}")
