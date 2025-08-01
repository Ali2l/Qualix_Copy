"""Test case service for managing test cases in Firestore."""

from typing import Dict, Any, List, Optional
from datetime import datetime
from firebase_admin import firestore
from fastapi import HTTPException, status


class TestCaseService:
    """Service for test case operations."""
    
    def __init__(self):
        """Initialize the test case service."""
        self.db = firestore.client()
        self.collection_name = "generated_testcases"
    
    async def get_test_cases(
        self,
        tenant_id: str,
        user_story_id: Optional[str] = None,
        project_id: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        test_type: Optional[str] = None,
        search: Optional[str] = None,
        page: int = 1,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Get test cases with optional filtering.
        
        Args:
            tenant_id: Tenant ID for filtering
            user_story_id: Optional user story ID filter
            project_id: Optional project ID filter
            status: Optional status filter
            priority: Optional priority filter
            test_type: Optional type filter
            search: Optional search term
            page: Page number for pagination
            limit: Number of items per page
            
        Returns:
            Dictionary containing test cases and pagination info
        """
        try:
            # Build query
            query = self.db.collection(self.collection_name).where("tenant_id", "==", tenant_id)
            
            if user_story_id:
                query = query.where("user_story_id", "==", user_story_id)
            
            if project_id:
                query = query.where("project_id", "==", project_id)
            
            if status:
                query = query.where("status", "==", status)
            
            if priority:
                query = query.where("priority", "==", priority)
            
            if test_type:
                query = query.where("type", "==", test_type)
            
            # Execute query
            docs = list(query.stream())
            
            # Convert to list and apply client-side filtering for search
            test_cases = []
            for doc in docs:
                test_case_data = doc.to_dict()
                test_case_data["id"] = doc.id
                
                # Apply search filter
                if search:
                    search_lower = search.lower()
                    if not (search_lower in test_case_data.get("title", "").lower() or 
                           search_lower in test_case_data.get("description", "").lower()):
                        continue
                
                test_cases.append(test_case_data)
            
            # Apply pagination
            total = len(test_cases)
            start_idx = (page - 1) * limit
            end_idx = start_idx + limit
            paginated_test_cases = test_cases[start_idx:end_idx]
            
            return {
                "testCases": paginated_test_cases,
                "total": total,
                "page": page,
                "limit": limit
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get test cases: {str(e)}"
            )
    
    async def get_test_case(self, test_case_id: str, tenant_id: str) -> Dict[str, Any]:
        """
        Get a specific test case by ID.
        
        Args:
            test_case_id: Test case ID
            tenant_id: Tenant ID for security
            
        Returns:
            Test case data
        """
        try:
            doc = self.db.collection(self.collection_name).document(test_case_id).get()
            
            if not doc.exists:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Test case not found"
                )
            
            test_case_data = doc.to_dict()
            
            # Verify tenant access
            if test_case_data.get("tenant_id") != tenant_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
            
            test_case_data["id"] = doc.id
            return test_case_data
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get test case: {str(e)}"
            )
    
    async def create_test_case(
        self,
        test_case_data: Dict[str, Any],
        tenant_id: str,
        created_by: str
    ) -> Dict[str, Any]:
        """
        Create a new test case.
        
        Args:
            test_case_data: Test case data
            tenant_id: Tenant ID
            created_by: User ID who created the test case
            
        Returns:
            Created test case data
        """
        try:
            # Add metadata
            now = datetime.utcnow().isoformat() + 'Z'
            test_case_data.update({
                "tenant_id": tenant_id,
                "created_by": created_by,
                "created_at": now,
                "updated_at": now,
                "status": test_case_data.get("status", "draft"),
                "is_edited": False
            })
            
            # Create document
            doc_ref = self.db.collection(self.collection_name).document()
            doc_ref.set(test_case_data)
            
            # Return created test case
            test_case_data["id"] = doc_ref.id
            return test_case_data
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create test case: {str(e)}"
            )
    
    async def update_test_case(
        self,
        test_case_id: str,
        updates: Dict[str, Any],
        tenant_id: str,
        updated_by: str
    ) -> Dict[str, Any]:
        """
        Update an existing test case.
        
        Args:
            test_case_id: Test case ID
            updates: Fields to update
            tenant_id: Tenant ID for security
            updated_by: User ID who updated the test case
            
        Returns:
            Updated test case data
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(test_case_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Test case not found"
                )
            
            test_case_data = doc.to_dict()
            
            # Verify tenant access
            if test_case_data.get("tenant_id") != tenant_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
            
            # Add metadata
            updates.update({
                "updated_at": datetime.utcnow().isoformat() + 'Z',
                "updated_by": updated_by,
                "is_edited": True
            })
            
            # Update document
            doc_ref.update(updates)
            
            # Return updated test case
            test_case_data.update(updates)
            test_case_data["id"] = test_case_id
            return test_case_data
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update test case: {str(e)}"
            )
    
    async def update_test_case_status(
        self,
        test_case_id: str,
        new_status: str,
        tenant_id: str,
        updated_by: str,
        review_comments: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Update test case status (approve/reject/etc).
        
        Args:
            test_case_id: Test case ID
            new_status: New status value
            tenant_id: Tenant ID for security
            updated_by: User ID who updated the status
            review_comments: Optional review comments
            
        Returns:
            Updated test case data
        """
        try:
            updates = {
                "status": new_status,
                "updated_at": datetime.utcnow().isoformat() + 'Z',
                "updated_by": updated_by
            }
            
            # Add review metadata for approval/rejection
            if new_status in ["approved", "rejected"]:
                updates.update({
                    "reviewed_by": updated_by,
                    "reviewed_at": datetime.utcnow().isoformat() + 'Z'
                })
                
                if review_comments:
                    updates["review_comments"] = review_comments
            
            return await self.update_test_case(test_case_id, updates, tenant_id, updated_by)
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update test case status: {str(e)}"
            )
    
    async def bulk_update_test_cases(
        self,
        test_case_ids: List[str],
        updates: Dict[str, Any],
        tenant_id: str,
        updated_by: str
    ) -> List[Dict[str, Any]]:
        """
        Bulk update multiple test cases.
        
        Args:
            test_case_ids: List of test case IDs
            updates: Fields to update
            tenant_id: Tenant ID for security
            updated_by: User ID who updated the test cases
            
        Returns:
            List of updated test case data
        """
        try:
            updated_test_cases = []
            
            # Add metadata
            updates.update({
                "updated_at": datetime.utcnow().isoformat() + 'Z',
                "updated_by": updated_by
            })
            
            # Update each test case
            for test_case_id in test_case_ids:
                try:
                    updated_test_case = await self.update_test_case(
                        test_case_id, updates.copy(), tenant_id, updated_by
                    )
                    updated_test_cases.append(updated_test_case)
                except HTTPException:
                    # Skip test cases that can't be updated (not found, access denied, etc.)
                    continue
            
            return updated_test_cases
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to bulk update test cases: {str(e)}"
            )
    
    async def delete_test_case(self, test_case_id: str, tenant_id: str) -> None:
        """
        Delete a test case.
        
        Args:
            test_case_id: Test case ID
            tenant_id: Tenant ID for security
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(test_case_id)
            doc = doc_ref.get()
            
            if not doc.exists:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Test case not found"
                )
            
            test_case_data = doc.to_dict()
            
            # Verify tenant access
            if test_case_data.get("tenant_id") != tenant_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
            
            # Delete document
            doc_ref.delete()
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete test case: {str(e)}"
            )