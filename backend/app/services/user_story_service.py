"""User story management service."""

from typing import List, Optional, Dict, Any
from datetime import datetime
from firebase_admin import firestore
from fastapi import HTTPException, status


class UserStoryService:
    """Service for user story management operations."""
    
    def __init__(self):
        """Initialize the user story service."""
        self.db = firestore.client()
        self.collection_name = "user_stories"
    
    async def list_user_stories(
        self, 
        tenant_id: str,
        project_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        sprint_filter: Optional[str] = None,
        release_filter: Optional[str] = None,
        search_query: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        List user stories with filtering and pagination.
        
        Args:
            tenant_id: Tenant ID for filtering
            project_id: Optional project ID filter
            status_filter: Optional status filter
            sprint_filter: Optional sprint filter
            release_filter: Optional release filter
            search_query: Optional search query
            limit: Maximum number of stories to return
            offset: Number of stories to skip
            
        Returns:
            List of user story data
        """
        try:
            # Start building the query with tenant isolation
            query = self.db.collection(self.collection_name).where("tenant_id", "==", tenant_id)
            
            # Add project filter if provided
            if project_id:
                query = query.where("project_id", "==", project_id)
            
            # Add status filter if provided
            if status_filter:
                query = query.where("status", "==", status_filter)
            
            # Add sprint filter if provided
            if sprint_filter:
                query = query.where("sprint", "==", sprint_filter)
            
            # Add release filter if provided
            if release_filter:
                query = query.where("release", "==", release_filter)
            
            # Apply sorting and pagination
            query = query.order_by("created_at", direction=firestore.Query.DESCENDING)
            
            if offset > 0:
                query = query.offset(offset)
            query = query.limit(limit)
            
            # Execute the query
            docs = query.stream()
            stories = []
            
            for doc in docs:
                story_data = doc.to_dict()
                story_data["id"] = doc.id
                
                # Apply search filter if provided (client-side filtering)
                if search_query and search_query.strip():
                    search_term = search_query.lower().strip()
                    story_title = story_data.get("title", "").lower()
                    story_desc = story_data.get("description", "").lower()
                    story_id = story_data.get("id", "").lower()
                    
                    if (search_term not in story_title and 
                        search_term not in story_desc and 
                        search_term not in story_id):
                        continue
                
                stories.append(story_data)
            
            return stories
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list user stories: {str(e)}"
            )
    
    async def get_user_story(self, story_id: str, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Get a user story by ID with tenant validation."""
        try:
            doc_ref = self.db.collection(self.collection_name).document(story_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                return None
            
            story_data = doc.to_dict()
            story_data["id"] = doc.id
            
            # Enforce tenant isolation
            if story_data.get("tenant_id") != tenant_id:
                return None
            
            return story_data
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve user story: {str(e)}"
            )
    
    async def get_stories_by_project(self, project_id: str, tenant_id: str) -> List[Dict[str, Any]]:
        """Get all user stories for a specific project."""
        return await self.list_user_stories(
            tenant_id=tenant_id,
            project_id=project_id,
            limit=1000  # Get all stories for the project
        )
    
    async def delete_user_story(self, story_id: str, tenant_id: str) -> bool:
        """
        Delete a user story and its associated test cases.
        
        Args:
            story_id: ID of the user story to delete
            tenant_id: Tenant ID for security validation
            
        Returns:
            True if deletion was successful, False if story not found
        """
        try:
            # First, verify the story exists and belongs to the tenant
            story = await self.get_user_story(story_id, tenant_id)
            if not story:
                return False
            
            # Delete associated test cases first
            testcases_query = (self.db.collection("generated_testcases")
                             .where("user_story_id", "==", story_id)
                             .where("tenant_id", "==", tenant_id))
            
            testcases_docs = list(testcases_query.stream())
            
            # Use batch to delete test cases
            batch = self.db.batch()
            for doc in testcases_docs:
                batch.delete(doc.reference)
            
            # Delete the user story
            story_ref = self.db.collection(self.collection_name).document(story_id)
            batch.delete(story_ref)
            
            # Commit the batch
            batch.commit()
            
            return True
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete user story: {str(e)}"
            )