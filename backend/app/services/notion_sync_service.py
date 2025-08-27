"""
Notion sync service for Qualix
Handles syncing Notion data to tenant database
"""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from .notion_service import NotionService

logger = logging.getLogger(__name__)


class NotionSyncService:
    """Service for syncing Notion data to Qualix database"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        """Initialize sync service with database connection"""
        self.db = db
    
    async def save_notion_config(self, api_token: str, base_url: str = "https://api.notion.com", enabled: bool = True) -> bool:
        """
        Save Notion configuration to database
        
        Args:
            api_token: Notion API token
            base_url: Notion API base URL
            enabled: Whether integration is enabled
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            settings_collection = self.db["tenant_settings"]
            
            # Use upsert to insert or update configuration
            result = await settings_collection.update_one(
                {"type": "notion_integration"},
                {
                    "$set": {
                        "type": "notion_integration",
                        "api_token": api_token,
                        "base_url": base_url,
                        "enabled": enabled,
                        "updated_at": datetime.utcnow()
                    }
                },
                upsert=True
            )
            
            logger.info(f"Notion config saved successfully. Upserted: {result.upserted_id is not None}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving Notion config: {e}")
            return False
    
    async def get_notion_config(self) -> Optional[Dict[str, Any]]:
        """
        Get Notion configuration from database
        
        Returns:
            Dict with configuration or None if not found
        """
        try:
            settings_collection = self.db["tenant_settings"]
            config = await settings_collection.find_one({"type": "notion_integration"})
            
            if config and config.get("enabled", False):
                return {
                    "api_token": config.get("api_token"),
                    "base_url": config.get("base_url", "https://api.notion.com"),
                    "notion_version": config.get("notion_version", "2022-06-28"),
                    "enabled": config.get("enabled", False)
                }
            return None
            
        except Exception as e:
            logger.error(f"Error getting Notion config: {e}")
            return None
    
    async def sync_databases(self, notion_service: NotionService) -> Dict[str, Any]:
        """
        Sync Notion databases to local database
        
        Args:
            notion_service: Configured Notion service instance
            
        Returns:
            Dict with sync results
        """
        try:
            logger.info("Starting Notion databases sync")
            
            # Fetch databases from Notion
            databases = await notion_service.get_databases()
            
            # Get databases collection
            databases_collection = self.db["notion_databases"]
            
            new_databases = 0
            updated_databases = 0
            
            for database in databases:
                database_id = database.get('id')
                if not database_id:
                    continue
                
                # Prepare database document
                database_doc = {
                    "notion_id": database_id,
                    "title": self._extract_title(database),
                    "description": database.get('description', []),
                    "properties": database.get('properties', {}),
                    "created_time": database.get('created_time'),
                    "last_edited_time": database.get('last_edited_time'),
                    "cover": database.get('cover'),
                    "icon": database.get('icon'),
                    "url": database.get('url'),
                    "archived": database.get('archived', False),
                    "synced_at": datetime.utcnow(),
                    "raw_data": database
                }
                
                # Upsert database
                result = await databases_collection.update_one(
                    {"notion_id": database_id},
                    {"$set": database_doc},
                    upsert=True
                )
                
                if result.upserted_id:
                    new_databases += 1
                else:
                    updated_databases += 1
            
            logger.info(f"Databases sync completed: {new_databases} new, {updated_databases} updated")
            
            return {
                "new_databases": new_databases,
                "updated_databases": updated_databases,
                "total_databases": len(databases)
            }
            
        except Exception as e:
            logger.error(f"Error syncing databases: {e}")
            raise
    
    async def sync_pages(self, notion_service: NotionService) -> Dict[str, Any]:
        """
        Sync Notion pages to local database
        
        Args:
            notion_service: Configured Notion service instance
            
        Returns:
            Dict with sync results
        """
        try:
            logger.info("Starting Notion pages sync")
            
            # Fetch pages from Notion
            pages = await notion_service.get_pages()
            
            # Get pages collection
            pages_collection = self.db["notion_pages"]
            
            new_pages = 0
            updated_pages = 0
            
            for page in pages:
                page_id = page.get('id')
                if not page_id:
                    continue
                
                # Prepare page document
                page_doc = {
                    "notion_id": page_id,
                    "title": self._extract_title(page),
                    "properties": page.get('properties', {}),
                    "created_time": page.get('created_time'),
                    "last_edited_time": page.get('last_edited_time'),
                    "cover": page.get('cover'),
                    "icon": page.get('icon'),
                    "url": page.get('url'),
                    "archived": page.get('archived', False),
                    "parent": page.get('parent'),
                    "synced_at": datetime.utcnow(),
                    "raw_data": page
                }
                
                # Upsert page
                result = await pages_collection.update_one(
                    {"notion_id": page_id},
                    {"$set": page_doc},
                    upsert=True
                )
                
                if result.upserted_id:
                    new_pages += 1
                else:
                    updated_pages += 1
            
            logger.info(f"Pages sync completed: {new_pages} new, {updated_pages} updated")
            
            return {
                "new_pages": new_pages,
                "updated_pages": updated_pages,
                "total_pages": len(pages)
            }
            
        except Exception as e:
            logger.error(f"Error syncing pages: {e}")
            raise
    
    async def sync_all_information(self, notion_service: NotionService) -> Dict[str, Any]:
        """
        Comprehensive sync of all Notion information
        
        Args:
            notion_service: Configured Notion service instance
            
        Returns:
            Dict with comprehensive sync results
        """
        logger.info("Starting comprehensive Notion sync")
        
        phases_completed = []
        phases_failed = []
        detailed_results = {}
        
        # Phase 1: Sync Databases
        try:
            logger.info("Phase 1: Syncing databases")
            databases_result = await self.sync_databases(notion_service)
            phases_completed.append("databases")
            detailed_results["databases"] = databases_result
            logger.info("Phase 1 completed: Databases synced")
        except Exception as e:
            logger.error(f"Phase 1 failed: {e}")
            phases_failed.append("databases")
            detailed_results["databases"] = {"error": str(e)}
        
        # Phase 2: Sync Pages
        try:
            logger.info("Phase 2: Syncing pages")
            pages_result = await self.sync_pages(notion_service)
            phases_completed.append("pages")
            detailed_results["pages"] = pages_result
            logger.info("Phase 2 completed: Pages synced")
        except Exception as e:
            logger.error(f"Phase 2 failed: {e}")
            phases_failed.append("pages")
            detailed_results["pages"] = {"error": str(e)}
        
        # Determine overall status
        total_phases = 2
        if len(phases_completed) == total_phases:
            overall_status = "completed"
        elif len(phases_completed) > 0:
            overall_status = "partial_success"
        else:
            overall_status = "failed"
        
        results = {
            "overall_status": overall_status,
            "phases_completed": phases_completed,
            "phases_failed": phases_failed,
            "total_phases": total_phases,
            "completed_count": len(phases_completed),
            "detailed_results": detailed_results,
            "sync_timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Comprehensive Notion sync {overall_status}: {len(phases_completed)}/{total_phases} phases completed")
        return results
    
    def _extract_title(self, notion_object: Dict[str, Any]) -> str:
        """
        Extract title from a Notion object (database or page)
        
        Args:
            notion_object: Notion database or page object
            
        Returns:
            str: Extracted title or default
        """
        try:
            # Try to get title from properties
            properties = notion_object.get('properties', {})
            
            # Look for title property
            for prop_name, prop_data in properties.items():
                if prop_data.get('type') == 'title':
                    title_array = prop_data.get('title', [])
                    if title_array:
                        return title_array[0].get('plain_text', 'Untitled')
            
            # Fallback: try to get from top-level properties
            if 'title' in notion_object:
                title_data = notion_object['title']
                if isinstance(title_data, list) and title_data:
                    return title_data[0].get('plain_text', 'Untitled')
                elif isinstance(title_data, str):
                    return title_data
            
            return 'Untitled'
            
        except Exception as e:
            logger.warning(f"Error extracting title: {e}")
            return 'Untitled'
