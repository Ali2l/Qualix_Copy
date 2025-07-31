"""Dashboard analytics service."""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from firebase_admin import firestore
from fastapi import HTTPException, status


class DashboardService:
    """Service for dashboard analytics and metrics."""
    
    def __init__(self):
        """Initialize the dashboard service."""
        self.db = firestore.client()
    
    async def get_dashboard_stats(
        self, 
        tenant_id: str,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get dashboard statistics for a tenant with optional project and release filtering.
        
        Args:
            tenant_id: Tenant ID for filtering
            project_id: Optional project ID filter
            release_id: Optional release ID filter
            
        Returns:
            Dictionary containing dashboard statistics
        """
        try:
            stats = {}
            
            # Get project statistics
            projects_query = self.db.collection("projects").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                projects_query = projects_query.where(firestore.FieldPath.document_id(), "==", project_id)
            
            projects = list(projects_query.stream())
            stats["totalProjects"] = len(projects)
            
            # Get user stories statistics
            stories_query = self.db.collection("user_stories").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                stories_query = stories_query.where("project_id", "==", project_id)
            if release_id and release_id != "all":
                stories_query = stories_query.where("release", "==", release_id)
            
            stories = list(stories_query.stream())
            stats["rawUserStories"] = len(stories)
            
            # Count cleaned vs raw stories
            cleaned_count = 0
            for story in stories:
                story_data = story.to_dict()
                if story_data.get("cleaned", False):
                    cleaned_count += 1
            
            stats["cleanedUserStories"] = cleaned_count
            
            # Get test cases statistics
            testcases_query = self.db.collection("generated_testcases").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                testcases_query = testcases_query.where("project_id", "==", project_id)
            if release_id and release_id != "all":
                testcases_query = testcases_query.where("release", "==", release_id)
            
            testcases = list(testcases_query.stream())
            stats["generatedTestCases"] = len(testcases)
            
            # Count valid vs invalid test cases
            valid_count = 0
            approved_count = 0
            for testcase in testcases:
                testcase_data = testcase.to_dict()
                if testcase_data.get("status") == "valid":
                    valid_count += 1
                if testcase_data.get("approved", False):
                    approved_count += 1
            
            stats["validTestCases"] = valid_count
            stats["invalidTestCases"] = len(testcases) - valid_count
            
            # Calculate approval rate
            if len(testcases) > 0:
                stats["approvalRate"] = round((approved_count / len(testcases)) * 100, 2)
            else:
                stats["approvalRate"] = 0.0
            
            # Get sprint mappings count
            sprints_query = self.db.collection("sprint_mappings").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                sprints_query = sprints_query.where("project_id", "==", project_id)
            if release_id and release_id != "all":
                sprints_query = sprints_query.where("release", "==", release_id)
            
            sprints = list(sprints_query.stream())
            stats["sprintMappings"] = len(sprints)
            
            return stats
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get dashboard stats: {str(e)}"
            )
    
    async def get_test_case_status_data(
        self, 
        tenant_id: str,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get test case status data for charts with optional filtering."""
        try:
            # Get test cases for the tenant with optional filters
            testcases_query = self.db.collection("generated_testcases").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                testcases_query = testcases_query.where("project_id", "==", project_id)
            if release_id and release_id != "all":
                testcases_query = testcases_query.where("release", "==", release_id)
            
            testcases = list(testcases_query.stream())
            
            # Group by project and count valid/invalid
            project_stats = {}
            for testcase in testcases:
                testcase_data = testcase.to_dict()
                project_id_key = testcase_data.get("project_id", "Unknown")
                status = testcase_data.get("status", "invalid")
                
                if project_id_key not in project_stats:
                    project_stats[project_id_key] = {"valid": 0, "invalid": 0}
                
                if status == "valid":
                    project_stats[project_id_key]["valid"] += 1
                else:
                    project_stats[project_id_key]["invalid"] += 1
            
            # Convert to chart format
            chart_data = []
            for proj_id, stats in project_stats.items():
                # Get project name
                try:
                    project_doc = self.db.collection("projects").document(proj_id).get()
                    project_name = project_doc.to_dict().get("name", f"Project {proj_id[:8]}") if project_doc.exists else f"Project {proj_id[:8]}"
                except:
                    project_name = f"Project {proj_id[:8]}"
                
                chart_data.append({
                    "name": project_name,
                    "valid": stats["valid"],
                    "invalid": stats["invalid"]
                })
            
            return chart_data[:6]  # Return top 6 projects
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get test case status data: {str(e)}"
            )
    
    async def get_approval_data(
        self, 
        tenant_id: str,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get approval rate data for pie chart with optional filtering."""
        try:
            testcases_query = self.db.collection("generated_testcases").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                testcases_query = testcases_query.where("project_id", "==", project_id)
            if release_id and release_id != "all":
                testcases_query = testcases_query.where("release", "==", release_id)
            
            testcases = list(testcases_query.stream())
            
            approved_count = 0
            total_count = len(testcases)
            
            for testcase in testcases:
                testcase_data = testcase.to_dict()
                if testcase_data.get("approved", False):
                    approved_count += 1
            
            if total_count == 0:
                return [
                    {"name": "Approved", "value": 0, "color": "#52c41a"},
                    {"name": "Unapproved", "value": 100, "color": "#ff4d4f"}
                ]
            
            approved_percentage = (approved_count / total_count) * 100
            unapproved_percentage = 100 - approved_percentage
            
            return [
                {"name": "Approved", "value": round(approved_percentage, 2), "color": "#52c41a"},
                {"name": "Unapproved", "value": round(unapproved_percentage, 2), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get approval data: {str(e)}"
            )
    
    async def get_time_series_data(
        self, 
        tenant_id: str, 
        days: int = 14,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get time series data for test cases generated over time with optional filtering."""
        try:
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            # Get test cases created in the date range
            testcases_query = (self.db.collection("generated_testcases")
                             .where("tenant_id", "==", tenant_id)
                             .where("created_at", ">=", start_date.isoformat() + 'Z')
                             .where("created_at", "<=", end_date.isoformat() + 'Z'))
            
            if project_id and project_id != "all":
                testcases_query = testcases_query.where("project_id", "==", project_id)
            if release_id and release_id != "all":
                testcases_query = testcases_query.where("release", "==", release_id)
            
            testcases = list(testcases_query.stream())
            
            # Group by date
            date_counts = {}
            for testcase in testcases:
                testcase_data = testcase.to_dict()
                created_at = testcase_data.get("created_at", "")
                
                try:
                    # Parse ISO date and extract date part
                    date_obj = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    date_key = date_obj.strftime('%Y-%m-%d')
                    
                    if date_key not in date_counts:
                        date_counts[date_key] = 0
                    date_counts[date_key] += 1
                except:
                    continue
            
            # Generate complete date range with zeros for missing dates
            chart_data = []
            current_date = start_date
            
            while current_date <= end_date:
                date_key = current_date.strftime('%Y-%m-%d')
                count = date_counts.get(date_key, 0)
                
                chart_data.append({
                    "date": date_key,
                    "testCases": count
                })
                
                current_date += timedelta(days=1)
            
            return chart_data
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get time series data: {str(e)}"
            )
    
    async def get_available_releases(self, tenant_id: str, project_id: Optional[str] = None) -> List[str]:
        """Get available releases for filtering."""
        try:
            # Get releases from user stories and test cases
            releases = set()
            
            # Get releases from user stories
            stories_query = self.db.collection("user_stories").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                stories_query = stories_query.where("project_id", "==", project_id)
            
            stories = list(stories_query.stream())
            for story in stories:
                story_data = story.to_dict()
                release = story_data.get("release")
                if release:
                    releases.add(release)
            
            # Get releases from test cases
            testcases_query = self.db.collection("generated_testcases").where("tenant_id", "==", tenant_id)
            if project_id and project_id != "all":
                testcases_query = testcases_query.where("project_id", "==", project_id)
            
            testcases = list(testcases_query.stream())
            for testcase in testcases:
                testcase_data = testcase.to_dict()
                release = testcase_data.get("release")
                if release:
                    releases.add(release)
            
            return sorted(list(releases))
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get available releases: {str(e)}"
            )