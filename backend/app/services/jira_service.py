"""
JIRA API integration service for Qualix
Handles communication with JIRA Cloud REST API
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import base64

logger = logging.getLogger(__name__)


class JIRAConnectionError(Exception):
    """Raised when JIRA connection fails"""
    pass


class JIRAAuthenticationError(Exception):
    """Raised when JIRA authentication fails"""
    pass


class JIRAService:
    """Service for interacting with JIRA Cloud API"""
    
    def __init__(self, base_url: str, email: str, api_token: str):
        """
        Initialize JIRA service
        
        Args:
            base_url: JIRA instance base URL (e.g., https://yourcompany.atlassian.net)
            email: User email for authentication
            api_token: JIRA API token
        """
        self.base_url = base_url.rstrip('/')
        self.email = email
        self.api_token = api_token
        
        # Create basic auth header
        auth_string = f"{email}:{api_token}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        
        self.headers = {
            "Authorization": f"Basic {auth_b64}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test JIRA connection using /myself endpoint
        
        Returns:
            Dict containing user information if connection successful
            
        Raises:
            JIRAAuthenticationError: If credentials are invalid
            JIRAConnectionError: If connection fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/rest/api/3/myself"
                logger.info(f"Testing JIRA connection to: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    user_info = response.json()
                    logger.info(f"JIRA connection successful for user: {user_info.get('emailAddress')}")
                    return user_info
                elif response.status_code == 401:
                    logger.error("JIRA authentication failed - invalid credentials")
                    raise JIRAAuthenticationError("Invalid JIRA credentials")
                else:
                    logger.error(f"JIRA connection failed with status: {response.status_code}")
                    raise JIRAConnectionError(f"JIRA connection failed: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("JIRA connection timeout")
            raise JIRAConnectionError("Connection timeout - JIRA server unreachable")
        except httpx.RequestError as e:
            logger.error(f"JIRA connection error: {e}")
            raise JIRAConnectionError(f"Connection error: {str(e)}")
    
    async def get_projects(self) -> List[Dict[str, Any]]:
        """
        Get all JIRA projects
        
        Returns:
            List of project dictionaries
            
        Raises:
            JIRAConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/rest/api/3/project"
                logger.info(f"Fetching JIRA projects from: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    projects = response.json()
                    logger.info(f"Retrieved {len(projects)} JIRA projects")
                    return projects
                else:
                    logger.error(f"Failed to fetch projects: {response.status_code}")
                    raise JIRAConnectionError(f"Failed to fetch projects: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("JIRA projects fetch timeout")
            raise JIRAConnectionError("Timeout fetching projects")
        except httpx.RequestError as e:
            logger.error(f"JIRA projects fetch error: {e}")
            raise JIRAConnectionError(f"Error fetching projects: {str(e)}")
    
    async def search_issues(self, jql: str, start_at: int = 0, max_results: int = 100) -> Dict[str, Any]:
        """
        Search JIRA issues using JQL
        
        Args:
            jql: JQL query string
            start_at: Starting index for pagination
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary containing issues and pagination info
            
        Raises:
            JIRAConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/rest/api/3/search"
                params = {
                    "jql": jql,
                    "startAt": start_at,
                    "maxResults": max_results,
                    "fields": "summary,description,issuetype,status,project,created,updated"
                }
                
                logger.info(f"Searching JIRA issues with JQL: {jql}")
                
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Retrieved {len(result.get('issues', []))} issues (total: {result.get('total', 0)})")
                    return result
                else:
                    logger.error(f"Failed to search issues: {response.status_code}")
                    raise JIRAConnectionError(f"Failed to search issues: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("JIRA issue search timeout")
            raise JIRAConnectionError("Timeout searching issues")
        except httpx.RequestError as e:
            logger.error(f"JIRA issue search error: {e}")
            raise JIRAConnectionError(f"Error searching issues: {str(e)}")
    
    async def get_all_issues_for_project(self, project_key: str) -> List[Dict[str, Any]]:
        """
        Get all issues for a specific project
        
        Args:
            project_key: JIRA project key
            
        Returns:
            List of all issues in the project
        """
        all_issues = []
        start_at = 0
        max_results = 100
        
        while True:
            jql = f"project = {project_key} ORDER BY created DESC"
            result = await self.search_issues(jql, start_at, max_results)
            
            issues = result.get('issues', [])
            all_issues.extend(issues)
            
            # Check if we've got all issues
            if len(issues) < max_results or start_at + len(issues) >= result.get('total', 0):
                break
                
            start_at += max_results
        
        logger.info(f"Retrieved {len(all_issues)} total issues for project {project_key}")
        return all_issues
    
    async def get_all_issues(self) -> List[Dict[str, Any]]:
        """
        Get all issues from all accessible projects
        
        Returns:
            List of all issues
        """
        all_issues = []
        start_at = 0
        max_results = 100
        
        while True:
            jql = "ORDER BY created DESC"
            result = await self.search_issues(jql, start_at, max_results)
            
            issues = result.get('issues', [])
            all_issues.extend(issues)
            
            # Check if we've got all issues
            if len(issues) < max_results or start_at + len(issues) >= result.get('total', 0):
                break
                
            start_at += max_results
        
        logger.info(f"Retrieved {len(all_issues)} total issues from JIRA")
        return all_issues
    
    async def get_issue(self, issue_key: str) -> Dict[str, Any]:
        """
        Get a specific issue by key
        
        Args:
            issue_key: JIRA issue key (e.g., 'PROJ-123')
            
        Returns:
            Issue dictionary
            
        Raises:
            JIRAConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
                logger.info(f"Fetching JIRA issue: {issue_key}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    issue = response.json()
                    logger.info(f"Retrieved issue: {issue_key}")
                    return issue
                else:
                    logger.error(f"Failed to fetch issue {issue_key}: {response.status_code}")
                    raise JIRAConnectionError(f"Failed to fetch issue: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error(f"JIRA issue fetch timeout: {issue_key}")
            raise JIRAConnectionError("Timeout fetching issue")
        except httpx.RequestError as e:
            logger.error(f"JIRA issue fetch error: {e}")
            raise JIRAConnectionError(f"Error fetching issue: {str(e)}")
