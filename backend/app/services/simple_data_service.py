"""Simple data service without complex queries."""

from typing import List, Dict, Any
from firebase_admin import firestore
from fastapi import HTTPException, status


class SimpleDataService:
    """Simple service for basic data operations without complex queries."""
    
    def __init__(self):
        """Initialize the service."""
        self.db = firestore.client()
    
    async def get_projects(self, tenant_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get projects for a tenant (simple query)."""
        try:
            # Simple query without sorting to avoid index requirements
            query = self.db.collection("projects").where("tenant_id", "==", tenant_id).limit(limit)
            docs = query.stream()
            
            projects = []
            for doc in docs:
                project_data = doc.to_dict()
                project_data["id"] = doc.id
                projects.append(project_data)
            
            return projects
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get projects: {str(e)}"
            )
    
    async def get_user_stories(self, tenant_id: str, project_id: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get user stories for a tenant (simple query)."""
        try:
            query = self.db.collection("user_stories").where("tenant_id", "==", tenant_id)
            
            if project_id:
                query = query.where("project_id", "==", project_id)
            
            query = query.limit(limit)
            docs = query.stream()
            
            stories = []
            for doc in docs:
                story_data = doc.to_dict()
                story_data["id"] = doc.id
                stories.append(story_data)
            
            return stories
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get user stories: {str(e)}"
            )
    
    async def get_requests(self, tenant_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get requests for a tenant (simple query)."""
        try:
            query = self.db.collection("requests").where("tenant_id", "==", tenant_id).limit(limit)
            docs = query.stream()
            
            requests = []
            for doc in docs:
                request_data = doc.to_dict()
                request_data["id"] = doc.id
                requests.append(request_data)
            
            return requests
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get requests: {str(e)}"
            )
    
    async def get_dashboard_stats(self, tenant_id: str) -> Dict[str, Any]:
        """Get dashboard statistics (simple counts)."""
        try:
            # Get limited documents to avoid timeout
            projects_query = self.db.collection("projects").where("tenant_id", "==", tenant_id).limit(100)
            stories_query = self.db.collection("user_stories").where("tenant_id", "==", tenant_id).limit(200)
            testcases_query = self.db.collection("generated_testcases").where("tenant_id", "==", tenant_id).limit(500)
            sprints_query = self.db.collection("sprint_mappings").where("tenant_id", "==", tenant_id).limit(100)
            
            # Get documents with timeout handling
            projects = []
            stories = []
            testcases = []
            sprints = []
            
            try:
                projects = list(projects_query.stream())
            except Exception as e:
                print(f"Error fetching projects: {e}")
            
            try:
                stories = list(stories_query.stream())
            except Exception as e:
                print(f"Error fetching stories: {e}")
            
            try:
                testcases = list(testcases_query.stream())
            except Exception as e:
                print(f"Error fetching testcases: {e}")
            
            try:
                sprints = list(sprints_query.stream())
            except Exception as e:
                print(f"Error fetching sprints: {e}")
            
            # Count cleaned stories
            cleaned_count = 0
            for story in stories:
                try:
                    story_data = story.to_dict()
                    if story_data.get("cleaned", False):
                        cleaned_count += 1
                except:
                    continue
            
            # Count valid/invalid test cases
            valid_count = 0
            approved_count = 0
            for testcase in testcases:
                try:
                    testcase_data = testcase.to_dict()
                    if testcase_data.get("status") == "valid":
                        valid_count += 1
                    if testcase_data.get("approved", False):
                        approved_count += 1
                except:
                    continue
            
            # Calculate approval rate
            approval_rate = 0.0
            if len(testcases) > 0:
                approval_rate = (approved_count / len(testcases)) * 100
            
            return {
                "totalProjects": len(projects),
                "rawUserStories": len(stories),
                "cleanedUserStories": cleaned_count,
                "generatedTestCases": len(testcases),
                "validTestCases": valid_count,
                "invalidTestCases": len(testcases) - valid_count,
                "sprintMappings": len(sprints),
                "approvalRate": round(approval_rate, 2)
            }
            
        except Exception as e:
            # Return default values if there's an error
            return {
                "totalProjects": 0,
                "rawUserStories": 0,
                "cleanedUserStories": 0,
                "generatedTestCases": 0,
                "validTestCases": 0,
                "invalidTestCases": 0,
                "sprintMappings": 0,
                "approvalRate": 0.0
            }