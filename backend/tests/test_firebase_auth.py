"""
Unit tests for Firebase authentication utility functions.
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi import HTTPException

from app.utils.firebase_auth import verify_id_token, set_custom_claims


class TestFirebaseAuth:
    """Test cases for Firebase authentication utilities."""

    @patch('app.utils.firebase_auth.auth')
    def test_verify_id_token_success(self, mock_auth):
        """Test successful ID token verification."""
        # Mock Firebase response
        mock_decoded_token = {
            "uid": "test-user-123",
            "email": "user@example.com",
            "claims": {
                "tenant_id": "test-tenant",
                "role": "project_manager",
                "approved": True
            }
        }
        mock_auth.verify_id_token.return_value = mock_decoded_token

        # Call the function
        result = verify_id_token("valid-token-123")

        # Verify Firebase SDK was called correctly
        mock_auth.verify_id_token.assert_called_once_with("valid-token-123")

        # Check the result structure
        assert result["uid"] == "test-user-123"
        assert result["email"] == "user@example.com"
        assert "claims" in result
        assert result["claims"]["tenant_id"] == "test-tenant"
        assert result["claims"]["role"] == "project_manager"
        assert result["claims"]["approved"] is True

    @patch('app.utils.firebase_auth.auth')
    def test_verify_id_token_invalid(self, mock_auth):
        """Test invalid ID token handling."""
        # Mock Firebase raising an InvalidIdTokenError
        mock_auth.verify_id_token.side_effect = mock_auth.InvalidIdTokenError("Invalid token")

        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            verify_id_token("invalid-token")

        # Verify exception details
        assert exc_info.value.status_code == 401
        assert "Invalid authentication token" in str(exc_info.value.detail)

    @patch('app.utils.firebase_auth.auth')
    def test_verify_id_token_expired(self, mock_auth):
        """Test expired ID token handling."""
        # Mock Firebase raising an ExpiredIdTokenError
        mock_auth.verify_id_token.side_effect = mock_auth.ExpiredIdTokenError("Token expired")

        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            verify_id_token("expired-token")

        # Verify exception details
        assert exc_info.value.status_code == 401
        assert "expired" in str(exc_info.value.detail).lower()

    @patch('app.utils.firebase_auth.auth')
    def test_verify_id_token_general_error(self, mock_auth):
        """Test general error handling during token verification."""
        # Mock a general exception
        mock_auth.verify_id_token.side_effect = Exception("Unexpected error")

        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            verify_id_token("problematic-token")

        # Verify exception details
        assert exc_info.value.status_code == 401
        assert "Authentication failed" in str(exc_info.value.detail)

    @patch('app.utils.firebase_auth.auth')
    def test_set_custom_claims_success(self, mock_auth):
        """Test successful setting of custom claims."""
        # Prepare test data
        uid = "user-123"
        claims = {
            "tenant_id": "tenant-456",
            "role": "qa_engineer",
            "approved": True
        }

        # Call the function
        set_custom_claims(uid, claims)

        # Verify Firebase SDK was called correctly
        mock_auth.set_custom_user_claims.assert_called_once_with(
            uid, 
            {
                "tenant_id": "tenant-456",
                "role": "qa_engineer",
                "approved": True
            }
        )

    @patch('app.utils.firebase_auth.auth')
    def test_set_custom_claims_with_defaults(self, mock_auth):
        """Test setting custom claims with default values."""
        # Prepare test data with missing fields
        uid = "user-123"
        claims = {
            "tenant_id": "tenant-456"
            # Missing role and approved
        }

        # Call the function
        set_custom_claims(uid, claims)

        # Verify Firebase SDK was called with defaults
        mock_auth.set_custom_user_claims.assert_called_once_with(
            uid,
            {
                "tenant_id": "tenant-456",
                "role": "viewer",  # Default value
                "approved": False  # Default value
            }
        )

    @patch('app.utils.firebase_auth.auth')
    def test_set_custom_claims_error(self, mock_auth):
        """Test error handling when setting custom claims fails."""
        # Mock Firebase raising an exception
        mock_auth.set_custom_user_claims.side_effect = Exception("Failed to set claims")

        # Prepare test data
        uid = "user-123"
        claims = {
            "tenant_id": "tenant-456",
            "role": "qa_engineer",
            "approved": True
        }

        # Call should raise HTTPException
        with pytest.raises(HTTPException) as exc_info:
            set_custom_claims(uid, claims)

        # Verify exception details
        assert exc_info.value.status_code == 500
        assert "Failed to set user claims" in str(exc_info.value.detail)
