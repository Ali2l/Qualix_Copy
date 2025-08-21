"""
MongoDB Activity Log Service
Handles audit logging for compliance and activity tracking.
"""

from typing import List, Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)


class MongoDBActivityLogService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db.audit_logs

    async def log_activity(
        self,
        actor_id: str,
        actor_email: str,
        actor_role: str,
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        tenant_id: str = None,
        metadata: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> str:
        """
        Log an activity/audit event.
        
        Args:
            actor_id: ID of the user performing the action
            actor_email: Email of the user performing the action
            actor_role: Role of the user performing the action
            action: Action performed (e.g., 'user.create', 'testcase.approve')
            entity_type: Type of entity affected (e.g., 'user', 'test_case', 'settings')
            entity_id: ID of the affected entity (optional)
            tenant_id: Tenant ID for multi-tenant isolation
            metadata: Additional action-specific data
            ip_address: Client IP address
            user_agent: Client user agent string
            
        Returns:
            str: ID of the created audit log entry
        """
        try:
            audit_entry = {
                "actor": {
                    "id": actor_id,
                    "email": actor_email,
                    "role": actor_role
                },
                "action": action,
                "entity": {
                    "type": entity_type,
                    "id": entity_id
                },
                "tenant_id": tenant_id,
                "metadata": metadata or {},
                "client": {
                    "ip_address": ip_address,
                    "user_agent": user_agent
                },
                "timestamp": datetime.now(timezone.utc),
                "created_at": datetime.now(timezone.utc)
            }
            
            result = await self.collection.insert_one(audit_entry)
            logger.info(f"Activity logged: {action} by {actor_email} on {entity_type}")
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")
            # Don't fail the main operation if audit logging fails
            return None

    async def get_activity_logs(
        self,
        tenant_id: str,
        limit: int = 100,
        offset: int = 0,
        actor_id: Optional[str] = None,
        action_filter: Optional[str] = None,
        entity_type_filter: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Retrieve activity logs with filtering and pagination.
        
        Args:
            tenant_id: Tenant ID for isolation
            limit: Maximum number of records to return
            offset: Number of records to skip
            actor_id: Filter by actor ID
            action_filter: Filter by action (supports wildcards like 'user.*')
            entity_type_filter: Filter by entity type
            start_date: Filter by start date
            end_date: Filter by end date
            
        Returns:
            Dict containing logs and metadata
        """
        try:
            # Build filter query
            filter_query = {"tenant_id": tenant_id}
            
            if actor_id:
                filter_query["actor.id"] = actor_id
            
            if action_filter:
                if '*' in action_filter:
                    # Support wildcard filtering
                    action_pattern = action_filter.replace('*', '.*')
                    filter_query["action"] = {"$regex": f"^{action_pattern}$", "$options": "i"}
                else:
                    filter_query["action"] = action_filter
            
            if entity_type_filter:
                filter_query["entity.type"] = entity_type_filter
            
            if start_date or end_date:
                date_filter = {}
                if start_date:
                    date_filter["$gte"] = start_date
                if end_date:
                    date_filter["$lte"] = end_date
                filter_query["timestamp"] = date_filter
            
            # Get total count
            total_count = await self.collection.count_documents(filter_query)
            
            # Get logs with pagination
            cursor = self.collection.find(filter_query).sort("timestamp", -1).skip(offset).limit(limit)
            logs = await cursor.to_list(length=limit)
            
            # Convert ObjectIds to strings
            for log in logs:
                log["_id"] = str(log["_id"])
            
            return {
                "logs": logs,
                "total_count": total_count,
                "limit": limit,
                "offset": offset,
                "has_more": total_count > (offset + limit)
            }
            
        except Exception as e:
            logger.error(f"Failed to retrieve activity logs: {e}")
            raise

    async def get_activity_stats(
        self,
        tenant_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get activity statistics for dashboard display.
        
        Args:
            tenant_id: Tenant ID for isolation
            start_date: Start date for stats (optional)
            end_date: End date for stats (optional)
            
        Returns:
            Dict containing activity statistics
        """
        try:
            # Build date filter
            match_filter = {"tenant_id": tenant_id}
            if start_date or end_date:
                date_filter = {}
                if start_date:
                    date_filter["$gte"] = start_date
                if end_date:
                    date_filter["$lte"] = end_date
                match_filter["timestamp"] = date_filter
            
            # Aggregation pipeline for stats
            pipeline = [
                {"$match": match_filter},
                {
                    "$group": {
                        "_id": {
                            "action_category": {
                                "$arrayElemAt": [
                                    {"$split": ["$action", "."]}, 0
                                ]
                            }
                        },
                        "count": {"$sum": 1}
                    }
                },
                {
                    "$group": {
                        "_id": None,
                        "total_activities": {"$sum": "$count"},
                        "action_breakdown": {
                            "$push": {
                                "category": "$_id.action_category",
                                "count": "$count"
                            }
                        }
                    }
                }
            ]
            
            result = await self.collection.aggregate(pipeline).to_list(length=1)
            
            if result:
                stats = result[0]
                return {
                    "total_activities": stats.get("total_activities", 0),
                    "action_breakdown": stats.get("action_breakdown", [])
                }
            else:
                return {
                    "total_activities": 0,
                    "action_breakdown": []
                }
                
        except Exception as e:
            logger.error(f"Failed to get activity stats: {e}")
            raise

    async def export_activity_logs(
        self,
        tenant_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        actor_id: Optional[str] = None,
        action_filter: Optional[str] = None,
        entity_type_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Export activity logs for CSV download.
        
        Args:
            tenant_id: Tenant ID for isolation
            start_date: Start date filter
            end_date: End date filter
            actor_id: Actor ID filter
            action_filter: Action filter (supports wildcards)
            entity_type_filter: Entity type filter
            
        Returns:
            List of flattened log entries suitable for CSV export
        """
        try:
            # Build filter query (same as get_activity_logs)
            filter_query = {"tenant_id": tenant_id}
            
            if actor_id:
                filter_query["actor.id"] = actor_id
            
            if action_filter:
                if '*' in action_filter:
                    action_pattern = action_filter.replace('*', '.*')
                    filter_query["action"] = {"$regex": f"^{action_pattern}$", "$options": "i"}
                else:
                    filter_query["action"] = action_filter
            
            if entity_type_filter:
                filter_query["entity.type"] = entity_type_filter
            
            if start_date or end_date:
                date_filter = {}
                if start_date:
                    date_filter["$gte"] = start_date
                if end_date:
                    date_filter["$lte"] = end_date
                filter_query["timestamp"] = date_filter
            
            # Get all matching logs (limit to reasonable size for export)
            cursor = self.collection.find(filter_query).sort("timestamp", -1).limit(10000)
            logs = await cursor.to_list(length=10000)
            
            # Flatten logs for CSV export
            flattened_logs = []
            for log in logs:
                flattened = {
                    "timestamp": log["timestamp"].isoformat() if log.get("timestamp") else "",
                    "actor_email": log.get("actor", {}).get("email", ""),
                    "actor_role": log.get("actor", {}).get("role", ""),
                    "action": log.get("action", ""),
                    "entity_type": log.get("entity", {}).get("type", ""),
                    "entity_id": log.get("entity", {}).get("id", ""),
                    "ip_address": log.get("client", {}).get("ip_address", ""),
                    "user_agent": log.get("client", {}).get("user_agent", ""),
                    "metadata": str(log.get("metadata", {}))
                }
                flattened_logs.append(flattened)
            
            return flattened_logs
            
        except Exception as e:
            logger.error(f"Failed to export activity logs: {e}")
            raise

    async def create_indexes(self):
        """Create necessary indexes for optimal query performance."""
        try:
            # Compound index for common queries
            await self.collection.create_index([
                ("tenant_id", 1),
                ("timestamp", -1)
            ], name="tenant_timestamp_idx")
            
            # Index for actor-based queries
            await self.collection.create_index([
                ("tenant_id", 1),
                ("actor.id", 1),
                ("timestamp", -1)
            ], name="tenant_actor_timestamp_idx")
            
            # Index for action-based queries
            await self.collection.create_index([
                ("tenant_id", 1),
                ("action", 1),
                ("timestamp", -1)
            ], name="tenant_action_timestamp_idx")
            
            # Index for entity-based queries
            await self.collection.create_index([
                ("tenant_id", 1),
                ("entity.type", 1),
                ("entity.id", 1),
                ("timestamp", -1)
            ], name="tenant_entity_timestamp_idx")
            
            logger.info("Activity log indexes created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create activity log indexes: {e}")
            raise
