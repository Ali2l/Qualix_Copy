"""
GitHub Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging
from datetime import datetime

from ..services.github_service import GitHubService, GitHubConnectionError, GitHubAuthenticationError
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/github", tags=["GitHub Integration"])


class GitHubConfigRequest(BaseModel):
    """Request model for GitHub configuration"""
    base_url: str = Field(..., description="GitHub base URL")
    token: str = Field(..., description="GitHub Personal Access Token (PAT)")


class GitHubConfigResponse(BaseModel):
    """Response model for GitHub configuration"""
    success: bool
    message: str
    config: Optional[Dict[str, Any]] = None


class GitHubSyncResponse(BaseModel):
    """Response model for GitHub sync operations"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None


@router.post("/config/test", response_model=GitHubConfigResponse)
async def test_github_connection(config: GitHubConfigRequest):
    """Test GitHub connection"""
    try:
        github_service = GitHubService(
            base_url=config.base_url,
            token=config.token
        )
        user_info = await github_service.test_connection()
        
        return GitHubConfigResponse(
            success=True,
            message="Connection successful",
            config={
                "user_name": user_info.get("name") or user_info.get("login", "Unknown"),
                "user_email": user_info.get("email", ""),
                "user_id": user_info.get("id", ""),
                "login": user_info.get("login", ""),
                "base_url": config.base_url,
                "enabled": False,
                "has_token": True,
                "last_sync": None,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
        )
    except GitHubAuthenticationError as e:
        return GitHubConfigResponse(
            success=False,
            message=f"Authentication failed: {str(e)}"
        )
    except GitHubConnectionError as e:
        return GitHubConfigResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error testing GitHub connection: {str(e)}")
        return GitHubConfigResponse(
            success=False,
            message="An unexpected error occurred"
        )


@router.post("/config/save", response_model=GitHubConfigResponse)
async def save_github_config(
    config: GitHubConfigRequest,
    request: Request
):
    """
    Save GitHub configuration after successful test
    """
    try:
        logger.info("Saving GitHub configuration")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # First test the connection
        github_service = GitHubService(
            base_url=config.base_url,
            token=config.token
        )
        user_info = await github_service.test_connection()
        
        # If connection successful, save configuration
        settings_collection = db["tenant_settings"]
        
        # Prepare configuration document
        config_doc = {
            "type": "github_integration",
            "base_url": config.base_url,
            "token": config.token,  # In production, encrypt this
            "enabled": True,
            "user_name": user_info.get("name") or user_info.get("login"),
            "user_email": user_info.get("email"),
            "user_id": user_info.get("id"),
            "login": user_info.get("login"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Upsert the configuration
        await settings_collection.replace_one(
            {"type": "github_integration"},
            config_doc,
            upsert=True
        )
        
        logger.info(f"SAVE: Successfully saved GitHub config to database {db_name}")
        return GitHubConfigResponse(
            success=True,
            message="GitHub configuration saved successfully",
            config={
                "user_name": user_info.get("name") or user_info.get("login"),
                "user_email": user_info.get("email"),
                "login": user_info.get("login"),
                "base_url": config.base_url,
                "enabled": True
            }
        )
            
    except GitHubAuthenticationError:
        return GitHubConfigResponse(
            success=False,
            message="Invalid GitHub credentials. Configuration not saved."
        )
    except GitHubConnectionError as e:
        return GitHubConfigResponse(
            success=False,
            message=f"GitHub connection failed. Configuration not saved: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error saving GitHub config: {e}")
        return GitHubConfigResponse(
            success=False,
            message="Failed to save GitHub configuration"
        )


@router.get("/config", response_model=GitHubConfigResponse)
async def get_github_config(
    request: Request
):
    """
    Get current GitHub configuration for the tenant.
    
    Args:
        request: FastAPI request object
        
    Returns:
        GitHubConfigResponse: Current configuration status
    """
    logger.info("Getting GitHub configuration")
    
    # Get tenant database using standardized approach
    db = await tenant_router.get_tenant_db_from_request(request)
    tenant_id = request.state.tenant_info["tenant_id"]
    db_name = db.name
    logger.info(f"LOAD: tenant_id={tenant_id} db={db_name}")
    
    try:
        # Get tenant settings collection
        settings_collection = db["tenant_settings"]
        
        # Find GitHub configuration
        github_config = await settings_collection.find_one({"type": "github_integration"})
        
        if not github_config:
            return GitHubConfigResponse(
                success=True,
                message="No GitHub configuration found",
                config={"enabled": False}
            )
        
        # Return config without sensitive data
        return GitHubConfigResponse(
            success=True,
            message="GitHub configuration retrieved",
            config={
                "enabled": github_config.get("enabled", False),
                "base_url": github_config.get("base_url"),
                "user_name": github_config.get("user_name"),
                "user_email": github_config.get("user_email"),
                "login": github_config.get("login"),
                "has_token": bool(github_config.get("token")),
                "last_sync": github_config.get("last_sync"),
                "created_at": github_config.get("created_at"),
                "updated_at": github_config.get("updated_at")
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting GitHub config: {e}")
        return GitHubConfigResponse(
            success=False,
            message="Failed to retrieve GitHub configuration"
        )


@router.post("/sync/repositories", response_model=GitHubSyncResponse)
async def sync_repositories(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync GitHub repositories to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        
        # Get GitHub configuration
        settings_collection = db["tenant_settings"]
        config = await settings_collection.find_one({"type": "github_integration"})
        
        if not config or not config.get("enabled"):
            return GitHubSyncResponse(
                success=False,
                message="GitHub not configured. Please configure GitHub integration first."
            )
        
        # Create GitHub service with saved credentials
        github_service = GitHubService(
            base_url=config["base_url"],
            token=config["token"]
        )
        
        # Sync repositories
        logger.info("Starting GitHub repositories sync")
        repositories = await github_service.get_repositories()
        
        # Save repositories to database
        repositories_collection = db["github_repositories"]
        new_repositories = 0
        updated_repositories = 0
        
        for repository in repositories:
            repository_id = repository.get("id")
            existing_repository = await repositories_collection.find_one({"id": repository_id})
            
            repository["synced_at"] = datetime.utcnow()
            repository["tenant_id"] = request.state.tenant_info["tenant_id"]
            
            if existing_repository:
                await repositories_collection.replace_one({"id": repository_id}, repository)
                updated_repositories += 1
            else:
                await repositories_collection.insert_one(repository)
                new_repositories += 1
        
        results = {
            "new_repositories": new_repositories,
            "updated_repositories": updated_repositories,
            "total_repositories": len(repositories)
        }
        
        return GitHubSyncResponse(
            success=True,
            message=f"Repositories sync completed. New: {new_repositories}, Updated: {updated_repositories}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing repositories: {e}")
        return GitHubSyncResponse(
            success=False,
            message=f"Failed to sync repositories: {str(e)}"
        )


@router.post("/sync/issues", response_model=GitHubSyncResponse)
async def sync_issues(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync GitHub issues to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        
        # Get GitHub configuration
        settings_collection = db["tenant_settings"]
        config = await settings_collection.find_one({"type": "github_integration"})
        
        if not config or not config.get("enabled"):
            return GitHubSyncResponse(
                success=False,
                message="GitHub not configured. Please configure GitHub integration first."
            )
        
        # Create GitHub service with saved credentials
        github_service = GitHubService(
            base_url=config["base_url"],
            token=config["token"]
        )
        
        # Get repositories first
        repositories = await github_service.get_repositories()
        
        # Sync issues for all repositories
        logger.info("Starting GitHub issues sync")
        issues_collection = db["github_issues"]
        
        total_issues = 0
        new_issues = 0
        updated_issues = 0
        
        for repository in repositories:
            repo_name = repository.get("name")
            repo_id = repository.get("id")
            
            try:
                issues = await github_service.get_issues(repo_name)
                
                for issue in issues:
                    issue_id = issue.get("id")
                    existing_issue = await issues_collection.find_one({"id": issue_id})
                    
                    issue["synced_at"] = datetime.utcnow()
                    issue["tenant_id"] = request.state.tenant_info["tenant_id"]
                    issue["repository_name"] = repo_name
                    issue["repository_id"] = repo_id
                    
                    if existing_issue:
                        await issues_collection.replace_one({"id": issue_id}, issue)
                        updated_issues += 1
                    else:
                        await issues_collection.insert_one(issue)
                        new_issues += 1
                    
                    total_issues += 1
                
            except Exception as e:
                logger.warning(f"Failed to sync issues for repository {repo_name}: {e}")
                continue
        
        results = {
            "new_issues": new_issues,
            "updated_issues": updated_issues,
            "total_issues": total_issues
        }
        
        return GitHubSyncResponse(
            success=True,
            message=f"Issues sync completed. New: {new_issues}, Updated: {updated_issues}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing issues: {e}")
        return GitHubSyncResponse(
            success=False,
            message=f"Failed to sync issues: {str(e)}"
        )


@router.post("/sync/all", response_model=GitHubSyncResponse)
async def sync_all(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Comprehensive GitHub sync: Repositories → Issues → Pull Requests → Members
    """
    try:
        # Get tenant database
        try:
            db = await tenant_router.get_tenant_db_from_request(request)
        except Exception as e:
            logger.warning(f"Could not get tenant database: {e}")
            return GitHubSyncResponse(
                success=False,
                message="Tenant context not available"
            )
            
        # Get GitHub configuration
        settings_collection = db["tenant_settings"]
        config = await settings_collection.find_one({"type": "github_integration"})
        
        if not config or not config.get("enabled"):
            return GitHubSyncResponse(
                success=False,
                message="GitHub not configured. Please configure GitHub integration first."
            )
        
        # Create GitHub service with saved credentials
        github_service = GitHubService(
            base_url=config["base_url"],
            token=config["token"]
        )
        
        # Execute comprehensive sync
        logger.info("Starting comprehensive GitHub sync (all information)")
        all_data = await github_service.get_all_data()
        
        tenant_id = request.state.tenant_info["tenant_id"]
        sync_timestamp = datetime.utcnow()
        
        # Sync repositories
        repositories_collection = db["github_repositories"]
        for repository in all_data["repositories"]:
            repository["synced_at"] = sync_timestamp
            repository["tenant_id"] = tenant_id
            await repositories_collection.replace_one(
                {"id": repository["id"]},
                repository,
                upsert=True
            )
        
        # Sync issues
        issues_collection = db["github_issues"]
        for issue in all_data["issues"]:
            issue["synced_at"] = sync_timestamp
            issue["tenant_id"] = tenant_id
            await issues_collection.replace_one(
                {"id": issue["id"]},
                issue,
                upsert=True
            )
        
        # Sync pull requests
        pull_requests_collection = db["github_pull_requests"]
        for pr in all_data["pull_requests"]:
            pr["synced_at"] = sync_timestamp
            pr["tenant_id"] = tenant_id
            await pull_requests_collection.replace_one(
                {"id": pr["id"]},
                pr,
                upsert=True
            )
        
        # Sync followers
        followers_collection = db["github_followers"]
        for follower in all_data["followers"]:
            follower["synced_at"] = sync_timestamp
            follower["tenant_id"] = tenant_id
            await followers_collection.replace_one(
                {"id": follower["id"]},
                follower,
                upsert=True
            )
        
        # Update last sync timestamp
        await settings_collection.update_one(
            {"type": "github_integration"},
            {"$set": {"last_sync": sync_timestamp, "updated_at": sync_timestamp}}
        )
        
        results = {
            "overall_status": "completed",
            "phases_completed": ["repositories", "issues", "pull_requests", "followers"],
            "phases_failed": [],
            "total_phases": 4,
            "completed_count": 4,
            "detailed_results": {
                "repositories": {"total_repositories": len(all_data["repositories"])},
                "issues": {"total_issues": len(all_data["issues"])},
                "pull_requests": {"total_pull_requests": len(all_data["pull_requests"])},
                "followers": {"total_followers": len(all_data["followers"])}
            },
            "sync_timestamp": sync_timestamp.isoformat()
        }
        
        return GitHubSyncResponse(
            success=True,
            message="Comprehensive sync completed: 4/4 phases completed",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error in comprehensive sync: {e}")
        return GitHubSyncResponse(
            success=False,
            message=f"Failed to complete comprehensive sync: {str(e)}"
        )


@router.delete("/config", response_model=GitHubConfigResponse)
async def disable_github_integration(
    request: Request
):
    """
    Disable GitHub integration by removing configuration
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        settings_collection = db["tenant_settings"]
        
        # Set enabled to False instead of deleting
        result = await settings_collection.update_one(
            {"type": "github_integration"},
            {
                "$set": {
                    "enabled": False,
                    "token": "",
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        if result.modified_count > 0:
            return GitHubConfigResponse(
                success=True,
                message="GitHub integration disabled successfully"
            )
        else:
            return GitHubConfigResponse(
                success=False,
                message="No GitHub integration found to disable"
            )
            
    except Exception as e:
        logger.error(f"Error disabling GitHub integration: {e}")
        return GitHubConfigResponse(
            success=False,
            message="Failed to disable GitHub integration"
        )
