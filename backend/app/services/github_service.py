"""
GitHub API integration service for Qualix
Handles communication with GitHub REST API
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class GitHubConnectionError(Exception):
    """Raised when GitHub connection fails"""
    pass


class GitHubAuthenticationError(Exception):
    """Raised when GitHub authentication fails"""
    pass


class GitHubService:
    """Service for interacting with GitHub API"""
    
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "Qualix-GitHub-Integration"
        }
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test GitHub connection using /user endpoint
        
        Returns:
            Dict containing user information if connection successful
            
        Raises:
            GitHubAuthenticationError: If credentials are invalid
            GitHubConnectionError: If connection fails
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = "https://api.github.com/user"
                logger.info(f"Testing GitHub connection to: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    user_info = response.json()
                    logger.info(f"GitHub connection successful for user: {user_info.get('login', 'Unknown')}")
                    return user_info
                elif response.status_code == 401:
                    logger.error("GitHub authentication failed - invalid credentials")
                    raise GitHubAuthenticationError("Invalid GitHub token")
                elif response.status_code == 403:
                    logger.error("GitHub access denied - insufficient permissions")
                    raise GitHubAuthenticationError("Access denied - check token permissions")
                else:
                    logger.error(f"GitHub connection failed with status: {response.status_code}")
                    raise GitHubConnectionError(f"GitHub connection failed: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitHub connection timeout")
            raise GitHubConnectionError("Connection timeout - GitHub server unreachable")
        except httpx.RequestError as e:
            logger.error(f"GitHub connection error: {e}")
            raise GitHubConnectionError(f"Connection error: {str(e)}")
    
    async def get_repositories(self) -> List[Dict[str, Any]]:
        """
        Get all repositories for the authenticated user
        
        Returns:
            List of repository dictionaries
            
        Raises:
            GitHubConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/user/repos"
                logger.info(f"Fetching GitHub repositories from: {url}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    repositories = response.json()
                    logger.info(f"Retrieved {len(repositories)} GitHub repositories")
                    return repositories
                else:
                    logger.error(f"Failed to fetch repositories: {response.status_code}")
                    raise GitHubConnectionError(f"Failed to fetch repositories: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitHub repositories fetch timeout")
            raise GitHubConnectionError("Timeout fetching repositories")
        except httpx.RequestError as e:
            logger.error(f"GitHub repositories fetch error: {e}")
            raise GitHubConnectionError(f"Error fetching repositories: {str(e)}")
    
    async def get_issues(self, repo_full_name: str) -> List[Dict[str, Any]]:
        """
        Get issues from a repository
        
        Args:
            repo_full_name: Full repository name (owner/repo)
            
        Returns:
            List of issue dictionaries
            
        Raises:
            GitHubConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/repos/{repo_full_name}/issues"
                logger.info(f"Fetching GitHub issues for repository {repo_full_name}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    issues = response.json()
                    logger.info(f"Retrieved {len(issues)} issues for repository {repo_full_name}")
                    return issues
                else:
                    logger.error(f"Failed to fetch issues: {response.status_code}")
                    raise GitHubConnectionError(f"Failed to fetch issues: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitHub issues fetch timeout")
            raise GitHubConnectionError("Timeout fetching issues")
        except httpx.RequestError as e:
            logger.error(f"GitHub issues fetch error: {e}")
            raise GitHubConnectionError(f"Error fetching issues: {str(e)}")
    
    async def get_pull_requests(self, repo_full_name: str) -> List[Dict[str, Any]]:
        """
        Get pull requests from a repository
        
        Args:
            repo_full_name: Full repository name (owner/repo)
            
        Returns:
            List of pull request dictionaries
            
        Raises:
            GitHubConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                url = f"{self.base_url}/repos/{repo_full_name}/pulls"
                logger.info(f"Fetching GitHub pull requests for repository {repo_full_name}")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    pull_requests = response.json()
                    logger.info(f"Retrieved {len(pull_requests)} pull requests for repository {repo_full_name}")
                    return pull_requests
                else:
                    logger.error(f"Failed to fetch pull requests: {response.status_code}")
                    raise GitHubConnectionError(f"Failed to fetch pull requests: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitHub pull requests fetch timeout")
            raise GitHubConnectionError("Timeout fetching pull requests")
        except httpx.RequestError as e:
            logger.error(f"GitHub pull requests fetch error: {e}")
            raise GitHubConnectionError(f"Error fetching pull requests: {str(e)}")
    
    async def get_user_followers(self) -> List[Dict[str, Any]]:
        """
        Get user followers
        
        Returns:
            List of follower dictionaries
            
        Raises:
            GitHubConnectionError: If request fails
        """
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                url = f"{self.base_url}/user/followers"
                logger.info(f"Fetching GitHub user followers")
                
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 200:
                    followers = response.json()
                    logger.info(f"Retrieved {len(followers)} user followers")
                    return followers
                else:
                    logger.error(f"Failed to fetch followers: {response.status_code}")
                    raise GitHubConnectionError(f"Failed to fetch followers: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("GitHub followers fetch timeout")
            raise GitHubConnectionError("Timeout fetching followers")
        except httpx.RequestError as e:
            logger.error(f"GitHub followers fetch error: {e}")
            raise GitHubConnectionError(f"Error fetching followers: {str(e)}")
    
    async def get_all_data(self) -> Dict[str, Any]:
        """
        Get comprehensive GitHub data
        
        Returns:
            Dict containing repositories, issues, pull requests, and members
        """
        all_data = {
            'repositories': [],
            'issues': [],
            'pull_requests': [],
            'followers': []
        }
        
        try:
            # Get repositories first
            repositories = await self.get_repositories()
            all_data['repositories'] = repositories
            
            # Get user followers
            try:
                followers = await self.get_user_followers()
                all_data['followers'] = followers
            except Exception as e:
                logger.warning(f"Failed to fetch user followers: {e}")
            
            # For each repository, get issues and pull requests
            for repo in repositories:
                repo_full_name = repo.get('full_name')
                repo_name = repo.get('name')
                
                try:
                    # Get issues for this repository
                    issues = await self.get_issues(repo_full_name)
                    for issue in issues:
                        issue['repository_name'] = repo_name
                        issue['repository_id'] = repo.get('id')
                    all_data['issues'].extend(issues)
                    
                    # Get pull requests for this repository
                    pull_requests = await self.get_pull_requests(repo_full_name)
                    for pr in pull_requests:
                        pr['repository_name'] = repo_name
                        pr['repository_id'] = repo.get('id')
                    all_data['pull_requests'].extend(pull_requests)
                    
                except Exception as e:
                    logger.warning(f"Failed to fetch some data for repository {repo_name}: {e}")
                    continue
            
        except GitHubConnectionError as e:
            logger.error(f"Failed to fetch GitHub data: {e}")
            raise
        
        logger.info(f"Retrieved GitHub data: {len(all_data['repositories'])} repositories, "
                   f"{len(all_data['issues'])} issues, "
                   f"{len(all_data['pull_requests'])} pull requests, "
                   f"{len(all_data['followers'])} followers")
        return all_data
