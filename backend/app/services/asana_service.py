"""
Asana API integration service for Qualix
Handles communication with Asana REST API
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class AsanaConnectionError(Exception):
    """Raised when Asana connection fails"""
    pass


class AsanaAuthenticationError(Exception):
    """Raised when Asana authentication fails"""
    pass


class AsanaService:
    """Service for interacting with Asana API"""
    
    def __init__(self, base_url: str, api_token: str):
        """
        Initialize Asana service
        
        Args:
            base_url: Asana base URL (e.g., https://app.asana.com)
            api_token: Asana API token (Personal Access Token)
        """
        self.base_url = base_url.rstrip('/')
        self.api_token = api_token
        
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test Asana connection using /users/me endpoint
        
        Returns:
            Dict containing user information if connection successful
            
        Raises:
            AsanaAuthenticationError: If credentials are invalid
            AsanaConnectionError: If connection fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/api/1.0/users/me"
                logger.info(f"Testing Asana connection to: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    user_info = data.get('data', {})
                    logger.info(f"Asana connection successful for user: {user_info.get('email')}")
                    return user_info
                elif response.status_code == 401:
                    logger.error("Asana authentication failed - invalid credentials")
                    raise AsanaAuthenticationError("Invalid Asana credentials")
                else:
                    logger.error(f"Asana connection failed with status: {response.status_code}")
                    raise AsanaConnectionError(f"Asana connection failed: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Asana connection timeout")
            raise AsanaConnectionError("Connection timeout - Asana server unreachable")
        except httpx.RequestError as e:
            logger.error(f"Asana connection error: {e}")
            raise AsanaConnectionError(f"Connection error: {str(e)}")
    
    async def get_workspaces(self) -> List[Dict[str, Any]]:
        """
        Get all Asana workspaces accessible to the user
        
        Returns:
            List of workspace dictionaries
            
        Raises:
            AsanaConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/api/1.0/workspaces"
                logger.info(f"Fetching Asana workspaces from: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    data = response.json()
                    workspaces = data.get('data', [])
                    logger.info(f"Retrieved {len(workspaces)} Asana workspaces")
                    return workspaces
                else:
                    logger.error(f"Failed to fetch workspaces: {response.status_code}")
                    raise AsanaConnectionError(f"Failed to fetch workspaces: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Asana workspaces fetch timeout")
            raise AsanaConnectionError("Timeout fetching workspaces")
        except httpx.RequestError as e:
            logger.error(f"Asana workspaces fetch error: {e}")
            raise AsanaConnectionError(f"Error fetching workspaces: {str(e)}")
    
    async def get_projects(self, workspace_gid: str = None) -> List[Dict[str, Any]]:
        """
        Get all Asana projects accessible to the user
        
        Args:
            workspace_gid: Optional workspace GID to filter projects
            
        Returns:
            List of project dictionaries
            
        Raises:
            AsanaConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/api/1.0/projects"
                params = {"opt_fields": "name,color,notes,created_at,modified_at,owner,public,archived"}
                
                if workspace_gid:
                    params["workspace"] = workspace_gid
                
                logger.info(f"Fetching Asana projects from: {url}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    projects = data.get('data', [])
                    logger.info(f"Retrieved {len(projects)} Asana projects")
                    return projects
                else:
                    logger.error(f"Failed to fetch projects: {response.status_code}")
                    raise AsanaConnectionError(f"Failed to fetch projects: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Asana projects fetch timeout")
            raise AsanaConnectionError("Timeout fetching projects")
        except httpx.RequestError as e:
            logger.error(f"Asana projects fetch error: {e}")
            raise AsanaConnectionError(f"Error fetching projects: {str(e)}")
    
    async def get_project_tasks(self, project_gid: str) -> List[Dict[str, Any]]:
        """
        Get all tasks for a specific project
        
        Args:
            project_gid: Asana project GID
            
        Returns:
            List of task dictionaries
            
        Raises:
            AsanaConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/api/1.0/projects/{project_gid}/tasks"
                params = {
                    "opt_fields": "name,notes,completed,completed_at,created_at,modified_at,due_on,assignee,tags,custom_fields,parent"
                }
                
                logger.info(f"Fetching tasks for project {project_gid}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    tasks = data.get('data', [])
                    logger.info(f"Retrieved {len(tasks)} tasks for project {project_gid}")
                    return tasks
                else:
                    logger.error(f"Failed to fetch tasks: {response.status_code}")
                    raise AsanaConnectionError(f"Failed to fetch tasks: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Asana tasks fetch timeout")
            raise AsanaConnectionError("Timeout fetching tasks")
        except httpx.RequestError as e:
            logger.error(f"Asana tasks fetch error: {e}")
            raise AsanaConnectionError(f"Error fetching tasks: {str(e)}")
    
    async def get_all_tasks(self) -> List[Dict[str, Any]]:
        """
        Get all tasks from all accessible projects
        
        Returns:
            List of all tasks
        """
        all_tasks = []
        
        try:
            # First get all workspaces
            workspaces = await self.get_workspaces()
            
            # Then get projects for each workspace and their tasks
            for workspace in workspaces:
                workspace_gid = workspace.get('gid')
                if workspace_gid:
                    try:
                        projects = await self.get_projects(workspace_gid)
                        
                        # Get tasks for each project
                        for project in projects:
                            project_gid = project.get('gid')
                            if project_gid:
                                try:
                                    tasks = await self.get_project_tasks(project_gid)
                                    # Add project and workspace info to each task
                                    for task in tasks:
                                        task['project_info'] = {
                                            'gid': project.get('gid'),
                                            'name': project.get('name'),
                                            'color': project.get('color')
                                        }
                                        task['workspace_info'] = {
                                            'gid': workspace.get('gid'),
                                            'name': workspace.get('name')
                                        }
                                    all_tasks.extend(tasks)
                                except AsanaConnectionError as e:
                                    logger.warning(f"Failed to fetch tasks for project {project_gid}: {e}")
                                    continue
                    except AsanaConnectionError as e:
                        logger.warning(f"Failed to fetch projects for workspace {workspace_gid}: {e}")
                        continue
        
        except AsanaConnectionError as e:
            logger.error(f"Failed to fetch workspaces: {e}")
            raise
        
        logger.info(f"Retrieved {len(all_tasks)} total tasks from Asana")
        return all_tasks
    
    async def get_task(self, task_gid: str) -> Dict[str, Any]:
        """
        Get a specific task by GID
        
        Args:
            task_gid: Asana task GID
            
        Returns:
            Task dictionary
            
        Raises:
            AsanaConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/api/1.0/tasks/{task_gid}"
                params = {
                    "opt_fields": "name,notes,completed,completed_at,created_at,modified_at,due_on,assignee,tags,custom_fields,parent,projects"
                }
                logger.info(f"Fetching Asana task: {task_gid}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    task = data.get('data', {})
                    logger.info(f"Retrieved task: {task_gid}")
                    return task
                else:
                    logger.error(f"Failed to fetch task {task_gid}: {response.status_code}")
                    raise AsanaConnectionError(f"Failed to fetch task: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error(f"Asana task fetch timeout: {task_gid}")
            raise AsanaConnectionError("Timeout fetching task")
        except httpx.RequestError as e:
            logger.error(f"Asana task fetch error: {e}")
            raise AsanaConnectionError(f"Error fetching task: {str(e)}")
    
    async def get_teams(self, workspace_gid: str) -> List[Dict[str, Any]]:
        """
        Get all teams for a specific workspace
        
        Args:
            workspace_gid: Asana workspace GID
            
        Returns:
            List of team dictionaries
            
        Raises:
            AsanaConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/api/1.0/teams"
                params = {
                    "workspace": workspace_gid,
                    "opt_fields": "name,description,organization"
                }
                
                logger.info(f"Fetching teams for workspace {workspace_gid}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    teams = data.get('data', [])
                    logger.info(f"Retrieved {len(teams)} teams for workspace {workspace_gid}")
                    return teams
                else:
                    logger.error(f"Failed to fetch teams for workspace {workspace_gid}: {response.status_code}")
                    raise AsanaConnectionError(f"Failed to fetch teams: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error(f"Asana teams fetch timeout for workspace {workspace_gid}")
            raise AsanaConnectionError("Timeout fetching teams")
        except httpx.RequestError as e:
            logger.error(f"Asana teams fetch error: {e}")
            raise AsanaConnectionError(f"Error fetching teams: {str(e)}")
