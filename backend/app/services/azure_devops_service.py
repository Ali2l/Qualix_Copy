"""
Azure DevOps API integration service for Qualix
Handles communication with Azure DevOps REST API
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import base64

logger = logging.getLogger(__name__)


class AzureDevOpsConnectionError(Exception):
    """Raised when Azure DevOps connection fails"""
    pass


class AzureDevOpsAuthenticationError(Exception):
    """Raised when Azure DevOps authentication fails"""
    pass


class AzureDevOpsService:
    """Service for interacting with Azure DevOps API"""
    
    def __init__(self, organization: str, token: str):
        """
        Initialize Azure DevOps service
        
        Args:
            organization: Azure DevOps organization name
            token: Personal Access Token (PAT)
        """
        self.organization = organization.strip()
        self.token = token
        
        # Create basic auth header (username can be empty for PAT)
        auth_string = f":{token}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        
        self.headers = {
            "Authorization": f"Basic {auth_b64}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test Azure DevOps connection using /profile/profiles/me endpoint
        
        Returns:
            Dict containing user profile information if connection successful
            
        Raises:
            AzureDevOpsAuthenticationError: If credentials are invalid
            AzureDevOpsConnectionError: If connection fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"https://vssps.dev.azure.com/{self.organization}/_apis/profile/profiles/me?api-version=7.0"
                logger.info(f"Testing Azure DevOps connection to: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    user_info = response.json()
                    logger.info(f"Azure DevOps connection successful for user: {user_info.get('emailAddress', 'Unknown')}")
                    return user_info
                elif response.status_code == 401:
                    logger.error("Azure DevOps authentication failed - invalid credentials")
                    raise AzureDevOpsAuthenticationError("Invalid Azure DevOps token or organization")
                elif response.status_code == 403:
                    logger.error("Azure DevOps access denied - insufficient permissions")
                    raise AzureDevOpsAuthenticationError("Access denied - check token permissions")
                else:
                    logger.error(f"Azure DevOps connection failed with status: {response.status_code}")
                    raise AzureDevOpsConnectionError(f"Azure DevOps connection failed: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Azure DevOps connection timeout")
            raise AzureDevOpsConnectionError("Connection timeout - Azure DevOps server unreachable")
        except httpx.RequestError as e:
            logger.error(f"Azure DevOps connection error: {e}")
            raise AzureDevOpsConnectionError(f"Connection error: {str(e)}")
    
    async def get_projects(self) -> List[Dict[str, Any]]:
        """
        Get all Azure DevOps projects
        
        Returns:
            List of project dictionaries
            
        Raises:
            AzureDevOpsConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"https://dev.azure.com/{self.organization}/_apis/projects?api-version=7.0"
                logger.info(f"Fetching Azure DevOps projects from: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    projects = data.get('value', [])
                    logger.info(f"Retrieved {len(projects)} Azure DevOps projects")
                    return projects
                else:
                    logger.error(f"Failed to fetch projects: {response.status_code}")
                    raise AzureDevOpsConnectionError(f"Failed to fetch projects: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Azure DevOps projects fetch timeout")
            raise AzureDevOpsConnectionError("Timeout fetching projects")
        except httpx.RequestError as e:
            logger.error(f"Azure DevOps projects fetch error: {e}")
            raise AzureDevOpsConnectionError(f"Error fetching projects: {str(e)}")
    
    async def get_work_items(self, project_id: str, wiql: str = None) -> List[Dict[str, Any]]:
        """
        Get work items from a project using WIQL query
        
        Args:
            project_id: Azure DevOps project ID
            wiql: Work Item Query Language string (optional)
            
        Returns:
            List of work item dictionaries
            
        Raises:
            AzureDevOpsConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                # Default WIQL to get all work items
                if not wiql:
                    wiql = f"SELECT [System.Id], [System.Title], [System.State], [System.WorkItemType] FROM WorkItems WHERE [System.TeamProject] = '{project_id}'"
                
                url = f"https://dev.azure.com/{self.organization}/{project_id}/_apis/wit/wiql?api-version=7.0"
                logger.info(f"Querying Azure DevOps work items for project {project_id}")
                
                payload = {"query": wiql}
                response = await client.post(url, headers=self.headers, json=payload)
                
                if response.status_code == 200:
                    query_result = response.json()
                    work_item_refs = query_result.get('workItems', [])
                    
                    if not work_item_refs:
                        logger.info(f"No work items found for project {project_id}")
                        return []
                    
                    # Get detailed work item information
                    work_item_ids = [str(item['id']) for item in work_item_refs]
                    ids_param = ','.join(work_item_ids)
                    
                    detail_url = f"https://dev.azure.com/{self.organization}/_apis/wit/workitems?ids={ids_param}&api-version=7.0"
                    detail_response = await client.get(detail_url, headers=self.headers)
                    
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        work_items = detail_data.get('value', [])
                        logger.info(f"Retrieved {len(work_items)} work items for project {project_id}")
                        return work_items
                    else:
                        logger.error(f"Failed to fetch work item details: {detail_response.status_code}")
                        return work_item_refs  # Return basic info if details fail
                else:
                    logger.error(f"Failed to query work items: {response.status_code}")
                    raise AzureDevOpsConnectionError(f"Failed to query work items: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Azure DevOps work items fetch timeout")
            raise AzureDevOpsConnectionError("Timeout fetching work items")
        except httpx.RequestError as e:
            logger.error(f"Azure DevOps work items fetch error: {e}")
            raise AzureDevOpsConnectionError(f"Error fetching work items: {str(e)}")
    
    async def get_repositories(self, project_id: str) -> List[Dict[str, Any]]:
        """
        Get all repositories for a project
        
        Args:
            project_id: Azure DevOps project ID
            
        Returns:
            List of repository dictionaries
            
        Raises:
            AzureDevOpsConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"https://dev.azure.com/{self.organization}/{project_id}/_apis/git/repositories?api-version=7.0"
                logger.info(f"Fetching repositories for project {project_id}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    repositories = data.get('value', [])
                    logger.info(f"Retrieved {len(repositories)} repositories for project {project_id}")
                    return repositories
                else:
                    logger.error(f"Failed to fetch repositories: {response.status_code}")
                    raise AzureDevOpsConnectionError(f"Failed to fetch repositories: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Azure DevOps repositories fetch timeout")
            raise AzureDevOpsConnectionError("Timeout fetching repositories")
        except httpx.RequestError as e:
            logger.error(f"Azure DevOps repositories fetch error: {e}")
            raise AzureDevOpsConnectionError(f"Error fetching repositories: {str(e)}")
    
    async def get_builds(self, project_id: str) -> List[Dict[str, Any]]:
        """
        Get build definitions for a project
        
        Args:
            project_id: Azure DevOps project ID
            
        Returns:
            List of build definition dictionaries
            
        Raises:
            AzureDevOpsConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"https://dev.azure.com/{self.organization}/{project_id}/_apis/build/definitions?api-version=7.0"
                logger.info(f"Fetching build definitions for project {project_id}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    builds = data.get('value', [])
                    logger.info(f"Retrieved {len(builds)} build definitions for project {project_id}")
                    return builds
                else:
                    logger.error(f"Failed to fetch build definitions: {response.status_code}")
                    raise AzureDevOpsConnectionError(f"Failed to fetch build definitions: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Azure DevOps builds fetch timeout")
            raise AzureDevOpsConnectionError("Timeout fetching builds")
        except httpx.RequestError as e:
            logger.error(f"Azure DevOps builds fetch error: {e}")
            raise AzureDevOpsConnectionError(f"Error fetching builds: {str(e)}")
    
    async def get_all_data(self) -> Dict[str, Any]:
        """
        Get comprehensive Azure DevOps data
        
        Returns:
            Dict containing projects, work items, repositories, and builds
        """
        all_data = {
            'projects': [],
            'work_items': [],
            'repositories': [],
            'builds': []
        }
        
        try:
            # Get projects first
            projects = await self.get_projects()
            all_data['projects'] = projects
            
            # For each project, get work items, repositories, and builds
            for project in projects:
                project_id = project.get('id')
                project_name = project.get('name')
                
                try:
                    # Get work items for this project
                    work_items = await self.get_work_items(project_id)
                    for item in work_items:
                        item['project_id'] = project_id
                        item['project_name'] = project_name
                    all_data['work_items'].extend(work_items)
                    
                    # Get repositories for this project
                    repositories = await self.get_repositories(project_id)
                    for repo in repositories:
                        repo['project_id'] = project_id
                        repo['project_name'] = project_name
                    all_data['repositories'].extend(repositories)
                    
                    # Get builds for this project
                    builds = await self.get_builds(project_id)
                    for build in builds:
                        build['project_id'] = project_id
                        build['project_name'] = project_name
                    all_data['builds'].extend(builds)
                    
                except Exception as e:
                    logger.warning(f"Failed to fetch some data for project {project_name}: {e}")
                    continue
            
        except AzureDevOpsConnectionError as e:
            logger.error(f"Failed to fetch Azure DevOps data: {e}")
            raise
        
        logger.info(f"Retrieved Azure DevOps data: {len(all_data['projects'])} projects, "
                   f"{len(all_data['work_items'])} work items, "
                   f"{len(all_data['repositories'])} repositories, "
                   f"{len(all_data['builds'])} builds")
        return all_data
