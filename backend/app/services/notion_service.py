"""
Notion API integration service for Qualix
Handles communication with Notion REST API
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class NotionConnectionError(Exception):
    """Raised when Notion connection fails"""
    pass


class NotionAuthenticationError(Exception):
    """Raised when Notion authentication fails"""
    pass


class NotionService:
    """Service for interacting with Notion API"""
    
    # Fixed Notion API version
    NOTION_VERSION = "2022-06-28"
    
    def __init__(self, api_token: str, base_url: str = "https://api.notion.com"):
        """
        Initialize Notion service
        
        Args:
            api_token: Notion API token (Internal Integration Token)
            base_url: Notion API base URL (default: https://api.notion.com)
        """
        self.base_url = base_url.rstrip('/')  # Remove trailing slash if present
        self.api_token = api_token
        
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Notion-Version": self.NOTION_VERSION
        }
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test Notion connection using /v1/users/me endpoint
        
        Returns:
            Dict containing user information if connection successful
            
        Raises:
            NotionAuthenticationError: If credentials are invalid
            NotionConnectionError: If connection fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/v1/users/me"
                logger.info(f"Testing Notion connection to: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Notion connection successful for user: {data.get('name', 'Unknown')}")
                    return data
                elif response.status_code == 401:
                    logger.error("Notion authentication failed - invalid credentials")
                    raise NotionAuthenticationError("Invalid Notion API token")
                else:
                    logger.error(f"Notion connection failed with status: {response.status_code}")
                    raise NotionConnectionError(f"Notion connection failed: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Notion connection timeout")
            raise NotionConnectionError("Connection timeout - Notion server unreachable")
        except httpx.RequestError as e:
            logger.error(f"Notion connection error: {e}")
            raise NotionConnectionError(f"Connection error: {str(e)}")
    
    async def get_databases(self) -> List[Dict[str, Any]]:
        """
        Get all Notion databases accessible to the integration
        
        Returns:
            List of database dictionaries
            
        Raises:
            NotionConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/v1/search"
                
                # Search for databases
                payload = {
                    "filter": {
                        "value": "database",
                        "property": "object"
                    },
                    "sort": {
                        "direction": "ascending",
                        "timestamp": "last_edited_time"
                    }
                }
                
                logger.info(f"Fetching Notion databases from: {url}")
                
                response = await client.post(url, headers=self.headers, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    databases = data.get('results', [])
                    logger.info(f"Retrieved {len(databases)} Notion databases")
                    return databases
                else:
                    logger.error(f"Failed to fetch databases: {response.status_code}")
                    raise NotionConnectionError(f"Failed to fetch databases: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Notion databases fetch timeout")
            raise NotionConnectionError("Timeout fetching databases")
        except httpx.RequestError as e:
            logger.error(f"Notion databases fetch error: {e}")
            raise NotionConnectionError(f"Error fetching databases: {str(e)}")
    
    async def get_pages(self) -> List[Dict[str, Any]]:
        """
        Get all Notion pages accessible to the integration
        
        Returns:
            List of page dictionaries
            
        Raises:
            NotionConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/v1/search"
                
                # Search for pages
                payload = {
                    "filter": {
                        "value": "page",
                        "property": "object"
                    },
                    "sort": {
                        "direction": "ascending",
                        "timestamp": "last_edited_time"
                    }
                }
                
                logger.info(f"Fetching Notion pages from: {url}")
                
                response = await client.post(url, headers=self.headers, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    pages = data.get('results', [])
                    logger.info(f"Retrieved {len(pages)} Notion pages")
                    return pages
                else:
                    logger.error(f"Failed to fetch pages: {response.status_code}")
                    raise NotionConnectionError(f"Failed to fetch pages: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Notion pages fetch timeout")
            raise NotionConnectionError("Timeout fetching pages")
        except httpx.RequestError as e:
            logger.error(f"Notion pages fetch error: {e}")
            raise NotionConnectionError(f"Error fetching pages: {str(e)}")
    
    async def get_database_pages(self, database_id: str) -> List[Dict[str, Any]]:
        """
        Get all pages from a specific database
        
        Args:
            database_id: Notion database ID
            
        Returns:
            List of page dictionaries
            
        Raises:
            NotionConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/v1/databases/{database_id}/query"
                
                logger.info(f"Fetching pages from database {database_id}")
                
                response = await client.post(url, headers=self.headers, json={})
                
                if response.status_code == 200:
                    data = response.json()
                    pages = data.get('results', [])
                    logger.info(f"Retrieved {len(pages)} pages from database {database_id}")
                    return pages
                else:
                    logger.error(f"Failed to fetch database pages: {response.status_code}")
                    raise NotionConnectionError(f"Failed to fetch database pages: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Notion database pages fetch timeout")
            raise NotionConnectionError("Timeout fetching database pages")
        except httpx.RequestError as e:
            logger.error(f"Notion database pages fetch error: {e}")
            raise NotionConnectionError(f"Error fetching database pages: {str(e)}")
    
    async def get_page(self, page_id: str) -> Dict[str, Any]:
        """
        Get a specific page by ID
        
        Args:
            page_id: Notion page ID
            
        Returns:
            Page dictionary
            
        Raises:
            NotionConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/v1/pages/{page_id}"
                logger.info(f"Fetching Notion page: {page_id}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Retrieved page: {page_id}")
                    return data
                else:
                    logger.error(f"Failed to fetch page {page_id}: {response.status_code}")
                    raise NotionConnectionError(f"Failed to fetch page: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error(f"Notion page fetch timeout: {page_id}")
            raise NotionConnectionError("Timeout fetching page")
        except httpx.RequestError as e:
            logger.error(f"Notion page fetch error: {e}")
            raise NotionConnectionError(f"Error fetching page: {str(e)}")
    
    async def get_database(self, database_id: str) -> Dict[str, Any]:
        """
        Get a specific database by ID
        
        Args:
            database_id: Notion database ID
            
        Returns:
            Database dictionary
            
        Raises:
            NotionConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/v1/databases/{database_id}"
                logger.info(f"Fetching Notion database: {database_id}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Retrieved database: {database_id}")
                    return data
                else:
                    logger.error(f"Failed to fetch database {database_id}: {response.status_code}")
                    raise NotionConnectionError(f"Failed to fetch database: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error(f"Notion database fetch timeout: {database_id}")
            raise NotionConnectionError("Timeout fetching database")
        except httpx.RequestError as e:
            logger.error(f"Notion database fetch error: {e}")
            raise NotionConnectionError(f"Error fetching database: {str(e)}")
    
    async def get_all_content(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get all accessible content from Notion (databases and pages)
        
        Returns:
            Dict with 'databases' and 'pages' keys containing respective content
        """
        all_content = {
            'databases': [],
            'pages': []
        }
        
        try:
            # Get all databases
            databases = await self.get_databases()
            all_content['databases'] = databases
            
            # Get all pages
            pages = await self.get_pages()
            all_content['pages'] = pages
            
        except NotionConnectionError as e:
            logger.error(f"Failed to fetch Notion content: {e}")
            raise
        
        logger.info(f"Retrieved {len(all_content['databases'])} databases and {len(all_content['pages'])} pages from Notion")
        return all_content
