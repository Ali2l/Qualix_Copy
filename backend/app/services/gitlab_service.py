"""
GitLab API integration service for Qualix
Handles communication with GitLab REST API
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class GitLabConnectionError(Exception):
    """Raised when GitLab connection fails"""
    pass


class GitLabAuthenticationError(Exception):
    """Raised when GitLab authentication fails"""
    pass


class GitLabService:
    """Service for interacting with GitLab API"""
    
    def __init__(self, base_url: str, api_token: str):
        """
        Initialize GitLab service
        
        Args:
            base_url: GitLab instance base URL (e.g., https://gitlab.com)
            api_token: GitLab API token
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
        Test GitLab connection using /user endpoint
        
        Returns:
            Dict containing user information if connection successful
            
        Raises:
            GitLabAuthenticationError: If credentials are invalid
            GitLabConnectionError: If connection fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/api/v4/user"
                logger.info(f"Testing GitLab connection to: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    user_info = response.json()
                    logger.info(f"GitLab connection successful for user: {user_info.get('email')}")
                    return user_info
                elif response.status_code == 401:
                    logger.error("GitLab authentication failed - invalid credentials")
                    raise GitLabAuthenticationError("Invalid GitLab credentials")
                else:
                    logger.error(f"GitLab connection failed with status: {response.status_code}")
                    raise GitLabConnectionError(f"GitLab connection failed: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitLab connection timeout")
            raise GitLabConnectionError("Connection timeout - GitLab server unreachable")
        except httpx.RequestError as e:
            logger.error(f"GitLab connection error: {e}")
            raise GitLabConnectionError(f"Connection error: {str(e)}")
    
    async def get_projects(self) -> List[Dict[str, Any]]:
        """
        Get all GitLab projects accessible to the user
        
        Returns:
            List of project dictionaries
            
        Raises:
            GitLabConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/api/v4/projects"
                params = {
                    "membership": "true",  # Only projects user is a member of
                    "per_page": 100
                }
                logger.info(f"Fetching GitLab projects from: {url}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    projects = response.json()
                    logger.info(f"Retrieved {len(projects)} GitLab projects")
                    return projects
                else:
                    logger.error(f"Failed to fetch projects: {response.status_code}")
                    raise GitLabConnectionError(f"Failed to fetch projects: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitLab projects fetch timeout")
            raise GitLabConnectionError("Timeout fetching projects")
        except httpx.RequestError as e:
            logger.error(f"GitLab projects fetch error: {e}")
            raise GitLabConnectionError(f"Error fetching projects: {str(e)}")
    
    async def get_project_issues(self, project_id: str) -> List[Dict[str, Any]]:
        """
        Get all issues for a specific project
        
        Args:
            project_id: GitLab project ID
            
        Returns:
            List of issue dictionaries
            
        Raises:
            GitLabConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/api/v4/projects/{project_id}/issues"
                params = {
                    "per_page": 100,
                    "order_by": "created_at",
                    "sort": "desc"
                }
                
                logger.info(f"Fetching issues for project {project_id}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    issues = response.json()
                    logger.info(f"Retrieved {len(issues)} issues for project {project_id}")
                    return issues
                else:
                    logger.error(f"Failed to fetch issues: {response.status_code}")
                    raise GitLabConnectionError(f"Failed to fetch issues: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitLab issues fetch timeout")
            raise GitLabConnectionError("Timeout fetching issues")
        except httpx.RequestError as e:
            logger.error(f"GitLab issues fetch error: {e}")
            raise GitLabConnectionError(f"Error fetching issues: {str(e)}")
    
    async def get_all_issues(self) -> List[Dict[str, Any]]:
        """
        Get all issues from all accessible projects
        
        Returns:
            List of all issues
        """
        all_issues = []
        
        try:
            # First get all projects
            projects = await self.get_projects()
            
            # Then get issues for each project
            for project in projects:
                project_id = project.get('id')
                if project_id:
                    try:
                        issues = await self.get_project_issues(str(project_id))
                        # Add project info to each issue
                        for issue in issues:
                            issue['project_info'] = {
                                'id': project.get('id'),
                                'name': project.get('name'),
                                'path': project.get('path_with_namespace'),
                                'web_url': project.get('web_url')
                            }
                        all_issues.extend(issues)
                    except GitLabConnectionError as e:
                        logger.warning(f"Failed to fetch issues for project {project_id}: {e}")
                        continue
        
        except GitLabConnectionError as e:
            logger.error(f"Failed to fetch projects: {e}")
            raise
        
        logger.info(f"Retrieved {len(all_issues)} total issues from GitLab")
        return all_issues
    
    async def get_project_merge_requests(self, project_id: str) -> List[Dict[str, Any]]:
        """
        Get all merge requests for a specific project
        
        Args:
            project_id: GitLab project ID
            
        Returns:
            List of merge request dictionaries
            
        Raises:
            GitLabConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/api/v4/projects/{project_id}/merge_requests"
                params = {
                    "per_page": 100,
                    "order_by": "created_at",
                    "sort": "desc"
                }
                
                logger.info(f"Fetching merge requests for project {project_id}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    merge_requests = response.json()
                    logger.info(f"Retrieved {len(merge_requests)} merge requests for project {project_id}")
                    return merge_requests
                else:
                    logger.error(f"Failed to fetch merge requests: {response.status_code}")
                    raise GitLabConnectionError(f"Failed to fetch merge requests: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitLab merge requests fetch timeout")
            raise GitLabConnectionError("Timeout fetching merge requests")
        except httpx.RequestError as e:
            logger.error(f"GitLab merge requests fetch error: {e}")
            raise GitLabConnectionError(f"Error fetching merge requests: {str(e)}")
    
    async def get_project_milestones(self, project_id: str) -> List[Dict[str, Any]]:
        """
        Get all milestones for a specific project
        
        Args:
            project_id: GitLab project ID
            
        Returns:
            List of milestone dictionaries
            
        Raises:
            GitLabConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/api/v4/projects/{project_id}/milestones"
                params = {"per_page": 100}
                
                logger.info(f"Fetching milestones for project {project_id}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    milestones = response.json()
                    logger.info(f"Retrieved {len(milestones)} milestones for project {project_id}")
                    return milestones
                else:
                    logger.error(f"Failed to fetch milestones: {response.status_code}")
                    raise GitLabConnectionError(f"Failed to fetch milestones: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitLab milestones fetch timeout")
            raise GitLabConnectionError("Timeout fetching milestones")
        except httpx.RequestError as e:
            logger.error(f"GitLab milestones fetch error: {e}")
            raise GitLabConnectionError(f"Error fetching milestones: {str(e)}")
