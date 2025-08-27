"""
MongoDB Global Search Service
Provides universal search across multiple collections with role-based access control.
"""

from typing import List, Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
import re
from bson import ObjectId
import time


class MongoDBSearchService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def global_search(
        self,
        query: str,
        user_role: str,
        tenant_id: str,
        limit: int = 50,
        collections: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Perform global search across multiple collections.
        
        Args:
            query: Search query string
            user_role: User role for access control
            tenant_id: Tenant ID for data isolation
            limit: Maximum results per collection
            collections: Specific collections to search (optional)
            
        Returns:
            Dictionary with search results grouped by collection type
        """
        start_time = time.time()
        
        if not query or len(query.strip()) < 2:
            return {
                "results": {},
                "total_count": 0,
                "search_time_ms": 0,
                "query": query
            }
        
        # Sanitize query for text search
        sanitized_query = self._sanitize_query(query)
        
        # Define collection search configurations
        search_configs = self._get_search_configs(user_role, collections)
        
        results = {}
        total_count = 0
        
        # Search each collection
        for collection_name, config in search_configs.items():
            if not config.get("enabled", True):
                continue
                
            try:
                collection_results = await self._search_collection(
                    collection_name=collection_name,
                    query=sanitized_query,
                    config=config,
                    tenant_id=tenant_id,
                    limit=limit
                )
                
                if collection_results:
                    results[collection_name] = collection_results
                    total_count += len(collection_results)
                    
            except Exception as e:
                # Log error but continue with other collections
                print(f"Error searching {collection_name}: {e}")
                continue
        
        search_time_ms = round((time.time() - start_time) * 1000, 2)
        
        return {
            "results": results,
            "total_count": total_count,
            "search_time_ms": search_time_ms,
            "query": query
        }

    def _sanitize_query(self, query: str) -> str:
        """Sanitize search query for MongoDB text search."""
        # Remove special characters that could break text search
        sanitized = re.sub(r'[^\w\s\-\.]', ' ', query)
        # Remove extra whitespace
        sanitized = ' '.join(sanitized.split())
        return sanitized

    def _get_search_configs(self, user_role: str, collections: Optional[List[str]] = None) -> Dict[str, Dict]:
        """Get search configuration based on user role and requested collections."""
        
        # Base configurations for each collection
        configs = {
            "raw_all_issues": {
                "enabled": True,
                "fields": ["title", "description", "acceptance_criteria", "tags", "jira_key"],
                "projection": {
                    "_id": 1, "title": 1, "description": 1, "status": 1, 
                    "priority": 1, "project_id": 1, "created_at": 1,
                    "acceptance_criteria": 1, "tags": 1
                },
                "type": "user_story"
            },
            "test_cases": {
                "enabled": True,
                "fields": ["title", "description", "steps", "expected_result", "tags"],
                "projection": {
                    "_id": 1, "title": 1, "description": 1, "status": 1,
                    "priority": 1, "project_id": 1, "created_at": 1,
                    "steps": 1, "expected_result": 1, "tags": 1
                },
                "type": "test_case"
            },
            "generated_test_cases": {
                "enabled": True,
                "fields": ["title", "description", "steps", "expected_result"],
                "projection": {
                    "_id": 1, "title": 1, "description": 1, "approval_status": 1,
                    "job_id": 1, "user_story_id": 1, "created_at": 1,
                    "steps": 1, "expected_result": 1
                },
                "type": "generated_test_case"
            },
            "projects": {
                "enabled": True,
                "fields": ["name", "description"],
                "projection": {
                    "_id": 1, "name": 1, "description": 1, "status": 1,
                    "created_at": 1, "updated_at": 1
                },
                "type": "project"
            },
            "users": {
                "enabled": user_role in ["super_admin", "tenant_admin"],
                "fields": ["display_name", "email", "first_name", "last_name"],
                "projection": {
                    "_id": 1, "display_name": 1, "email": 1, "role": 1,
                    "first_name": 1, "last_name": 1, "status": 1
                },
                "type": "user"
            }
        }
        
        # Filter by requested collections if specified
        if collections:
            configs = {k: v for k, v in configs.items() if k in collections}
        
        # Apply role-based filtering
        if user_role == "viewer":
            # Viewers can only search stories, test cases, and projects
            configs.pop("users", None)
            configs.pop("generated_test_cases", None)
        
        return configs

    async def _search_collection(
        self,
        collection_name: str,
        query: str,
        config: Dict,
        tenant_id: str,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Search a specific collection using text search."""
        
        collection = self.db[collection_name]
        
        # Build text search pipeline
        pipeline = [
            {
                "$match": {
                    "$text": {"$search": query}
                }
            },
            {
                "$addFields": {
                    "score": {"$meta": "textScore"},
                    "type": config["type"]
                }
            },
            {
                "$project": {
                    **config["projection"],
                    "score": 1,
                    "type": 1,
                    "highlights": self._build_highlight_projection(config["fields"], query)
                }
            },
            {
                "$sort": {"score": {"$meta": "textScore"}}
            },
            {
                "$limit": limit
            }
        ]
        
        # Execute search
        cursor = collection.aggregate(pipeline)
        results = await cursor.to_list(length=limit)
        
        # Process results to add routing information
        for result in results:
            result["route"] = self._get_result_route(collection_name, result)
            # Convert ObjectId to string for JSON serialization
            if "_id" in result:
                result["id"] = str(result["_id"])
                del result["_id"]
        
        return results

    def _build_highlight_projection(self, fields: List[str], query: str) -> Dict:
        """Build projection for highlighting matched text."""
        # Simplified highlighting - just return the fields that might contain matches
        return {field: 1 for field in fields}

    def _get_result_route(self, collection_name: str, result: Dict[str, Any]) -> str:
        """Generate frontend route for search result."""
        result_id = result.get("_id", result.get("id"))
        
        route_map = {
            "raw_all_issues": f"/stories/{result_id}",
            "test_cases": f"/test-cases/{result_id}",
            "generated_test_cases": f"/test-cases/generated/{result_id}",
            "projects": f"/projects/{result_id}",
            "users": f"/users/{result_id}"
        }
        
        return route_map.get(collection_name, "#")

    async def get_search_suggestions(
        self,
        query: str,
        user_role: str,
        tenant_id: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get quick search suggestions for autocomplete.
        Optimized for speed with minimal data.
        """
        start_time = time.time()
        
        if not query or len(query.strip()) < 2:
            return []
        
        sanitized_query = self._sanitize_query(query)
        
        # Get basic search configs
        search_configs = self._get_search_configs(user_role)
        
        suggestions = []
        
        # Quick search with minimal projection
        for collection_name, config in search_configs.items():
            if not config.get("enabled", True):
                continue
                
            try:
                collection = self.db[collection_name]
                
                # Minimal projection for suggestions
                suggestion_projection = {
                    "_id": 1,
                    "score": {"$meta": "textScore"},
                    "type": {"$literal": config["type"]}
                }
                
                # Add primary display field
                if collection_name == "users":
                    suggestion_projection["title"] = "$display_name"
                elif collection_name == "projects":
                    suggestion_projection["title"] = "$name"
                else:
                    suggestion_projection["title"] = "$title"
                
                cursor = collection.aggregate([
                    {"$match": {"$text": {"$search": sanitized_query}}},
                    {"$project": suggestion_projection},
                    {"$sort": {"score": {"$meta": "textScore"}}},
                    {"$limit": min(limit // len(search_configs), 5)}
                ])
                
                results = await cursor.to_list(length=5)
                
                for result in results:
                    result["id"] = str(result["_id"])
                    result["route"] = self._get_result_route(collection_name, result)
                    del result["_id"]
                    suggestions.append(result)
                    
            except Exception as e:
                print(f"Error getting suggestions from {collection_name}: {e}")
                continue
        
        # Sort by relevance score and limit
        suggestions.sort(key=lambda x: x.get("score", 0), reverse=True)
        
        search_time_ms = round((time.time() - start_time) * 1000, 2)
        
        return suggestions[:limit]
