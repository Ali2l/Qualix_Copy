"""
Unit tests for error response models.

This module tests the standardized error response models to ensure they
provide consistent error formatting and proper validation.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from backend.app.models.errors import (
    ErrorCode,
    ErrorSeverity,
    FieldError,
    ErrorDetail,
    ErrorResponse,
    ValidationErrorResponse,
    AuthenticationErrorResponse,
    AuthorizationErrorResponse,
    NotFoundErrorResponse,
    ServerErrorResponse,
    get_error_message,
    ERROR_MESSAGES
)


class TestErrorCode:
    """Test ErrorCode enum."""
    
    def test_error_code_values(self):
        """Test that error codes have expected string values."""
        assert ErrorCode.VALIDATION_ERROR == "VALIDATION_ERROR"
        assert ErrorCode.INVALID_TOKEN == "INVALID_TOKEN"
        assert ErrorCode.INSUFFICIENT_PERMISSIONS == "INSUFFICIENT_PERMISSIONS"
        assert ErrorCode.RESOURCE_NOT_FOUND == "RESOURCE_NOT_FOUND"
        assert ErrorCode.INTERNAL_SERVER_ERROR == "INTERNAL_SERVER_ERROR"
    
    def test_error_code_categories(self):
        """Test that error codes are properly categorized."""
        # Validation errors
        validation_codes = [
            ErrorCode.VALIDATION_ERROR,
            ErrorCode.MISSING_REQUIRED_FIELD,
            ErrorCode.INVALID_FIELD_FORMAT,
            ErrorCode.FIELD_LENGTH_VIOLATION
        ]
        for code in validation_codes:
            assert isinstance(code, ErrorCode)
        
        # Authentication errors
        auth_codes = [
            ErrorCode.AUTHENTICATION_REQUIRED,
            ErrorCode.INVALID_TOKEN,
            ErrorCode.EXPIRED_TOKEN
        ]
        for code in auth_codes:
            assert isinstance(code, ErrorCode)


class TestFieldError:
    """Test FieldError model."""
    
    def test_field_error_creation(self):
        """Test creating a field error."""
        error = FieldError(
            field="name",
            message="Field is required",
            code=ErrorCode.MISSING_REQUIRED_FIELD,
            value=None
        )
        
        assert error.field == "name"
        assert error.message == "Field is required"
        assert error.code == ErrorCode.MISSING_REQUIRED_FIELD
        assert error.value is None
    
    def test_field_error_with_value(self):
        """Test creating a field error with invalid value."""
        error = FieldError(
            field="email",
            message="Invalid email format",
            code=ErrorCode.INVALID_FIELD_FORMAT,
            value="invalid-email"
        )
        
        assert error.field == "email"
        assert error.value == "invalid-email"
    
    def test_field_error_serialization(self):
        """Test field error JSON serialization."""
        error = FieldError(
            field="name",
            message="Field is required",
            code=ErrorCode.MISSING_REQUIRED_FIELD
        )
        
        data = error.dict()
        assert data["field"] == "name"
        assert data["message"] == "Field is required"
        assert data["code"] == "MISSING_REQUIRED_FIELD"  # Enum value, not name


class TestErrorDetail:
    """Test ErrorDetail model."""
    
    def test_error_detail_creation(self):
        """Test creating an error detail."""
        detail = ErrorDetail(
            code=ErrorCode.VALIDATION_ERROR,
            message="Validation failed",
            field="name",
            value="",
            context={"min_length": 1}
        )
        
        assert detail.code == ErrorCode.VALIDATION_ERROR
        assert detail.message == "Validation failed"
        assert detail.field == "name"
        assert detail.value == ""
        assert detail.context == {"min_length": 1}
    
    def test_error_detail_minimal(self):
        """Test creating minimal error detail."""
        detail = ErrorDetail(
            code=ErrorCode.INTERNAL_SERVER_ERROR,
            message="Server error"
        )
        
        assert detail.code == ErrorCode.INTERNAL_SERVER_ERROR
        assert detail.message == "Server error"
        assert detail.field is None
        assert detail.value is None
        assert detail.context is None


class TestErrorResponse:
    """Test base ErrorResponse model."""
    
    def test_error_response_creation(self):
        """Test creating a basic error response."""
        response = ErrorResponse(
            code=ErrorCode.VALIDATION_ERROR,
            message="Request validation failed",
            path="/api/v1/projects",
            method="POST"
        )
        
        assert response.error is True
        assert response.code == ErrorCode.VALIDATION_ERROR
        assert response.message == "Request validation failed"
        assert response.path == "/api/v1/projects"
        assert response.method == "POST"
        assert isinstance(response.timestamp, datetime)
    
    def test_error_response_with_details(self):
        """Test error response with detailed information."""
        details = [
            ErrorDetail(
                code=ErrorCode.MISSING_REQUIRED_FIELD,
                message="Name is required",
                field="name"
            )
        ]
        
        response = ErrorResponse(
            code=ErrorCode.VALIDATION_ERROR,
            message="Validation failed",
            details=details,
            tenant_id="tenant-123",
            user_id="user-456"
        )
        
        assert len(response.details) == 1
        assert response.details[0].field == "name"
        assert response.tenant_id == "tenant-123"
        assert response.user_id == "user-456"
    
    def test_error_response_serialization(self):
        """Test error response JSON serialization."""
        response = ErrorResponse(
            code=ErrorCode.VALIDATION_ERROR,
            message="Validation failed"
        )
        
        data = response.dict()
        assert data["error"] is True
        assert data["code"] == "VALIDATION_ERROR"
        assert data["message"] == "Validation failed"
        assert "timestamp" in data
        assert isinstance(data["timestamp"], datetime)


class TestValidationErrorResponse:
    """Test ValidationErrorResponse model."""
    
    def test_validation_error_response_creation(self):
        """Test creating a validation error response."""
        field_errors = [
            FieldError(
                field="name",
                message="Field is required",
                code=ErrorCode.MISSING_REQUIRED_FIELD
            ),
            FieldError(
                field="email",
                message="Invalid email format",
                code=ErrorCode.INVALID_FIELD_FORMAT,
                value="invalid-email"
            )
        ]
        
        response = ValidationErrorResponse(
            message="Request validation failed with 2 error(s)",
            details=field_errors,
            path="/api/v1/projects",
            method="POST"
        )
        
        assert response.code == ErrorCode.VALIDATION_ERROR
        assert len(response.details) == 2
        assert response.details[0].field == "name"
        assert response.details[1].field == "email"
    
    def test_from_pydantic_error_mock(self):
        """Test creating validation error from mock Pydantic error."""
        # Create a mock validation error
        class MockValidationError(Exception):
            def errors(self):
                return [
                    {
                        'loc': ('name',),
                        'msg': 'field required',
                        'type': 'missing',
                        'input': {}
                    },
                    {
                        'loc': ('email',),
                        'msg': 'invalid email format',
                        'type': 'value_error',
                        'input': 'invalid-email'
                    }
                ]
        
        mock_error = MockValidationError()
        response = ValidationErrorResponse.from_pydantic_error(
            mock_error,
            path="/api/v1/projects",
            method="POST",
            request_id="req-123"
        )
        
        assert response.code == ErrorCode.VALIDATION_ERROR
        assert len(response.details) == 2
        assert response.details[0].field == "name"
        assert response.details[0].code == ErrorCode.MISSING_REQUIRED_FIELD
        assert response.details[1].field == "email"
        assert response.details[1].code == ErrorCode.INVALID_FIELD_FORMAT
        assert response.path == "/api/v1/projects"
        assert response.request_id == "req-123"
    
    def test_map_pydantic_error_types(self):
        """Test mapping Pydantic error types to our error codes."""
        assert ValidationErrorResponse._map_pydantic_error_type("missing") == ErrorCode.MISSING_REQUIRED_FIELD
        assert ValidationErrorResponse._map_pydantic_error_type("value_error") == ErrorCode.INVALID_FIELD_FORMAT
        assert ValidationErrorResponse._map_pydantic_error_type("string_too_short") == ErrorCode.FIELD_LENGTH_VIOLATION
        assert ValidationErrorResponse._map_pydantic_error_type("enum") == ErrorCode.INVALID_ENUM_VALUE
        assert ValidationErrorResponse._map_pydantic_error_type("unknown_type") == ErrorCode.VALIDATION_ERROR


class TestAuthenticationErrorResponse:
    """Test AuthenticationErrorResponse model."""
    
    def test_invalid_token_error(self):
        """Test creating invalid token error."""
        response = AuthenticationErrorResponse.invalid_token(
            path="/api/v1/projects",
            method="GET",
            request_id="req-123"
        )
        
        assert response.code == ErrorCode.INVALID_TOKEN
        assert "Invalid or expired" in response.message
        assert response.path == "/api/v1/projects"
        assert response.request_id == "req-123"
    
    def test_missing_token_error(self):
        """Test creating missing token error."""
        response = AuthenticationErrorResponse.missing_token(
            message="Authorization header required",
            path="/api/v1/projects"
        )
        
        assert response.code == ErrorCode.MISSING_AUTH_HEADER
        assert response.message == "Authorization header required"


class TestAuthorizationErrorResponse:
    """Test AuthorizationErrorResponse model."""
    
    def test_insufficient_permissions_error(self):
        """Test creating insufficient permissions error."""
        response = AuthorizationErrorResponse.insufficient_permissions(
            required_role="project_manager",
            user_role="qa_engineer",
            resource_type="project",
            action="update",
            path="/api/v1/projects/123",
            method="PUT",
            tenant_id="tenant-123",
            user_id="user-456"
        )
        
        assert response.code == ErrorCode.INSUFFICIENT_PERMISSIONS
        assert "project_manager" in response.message
        assert "qa_engineer" in response.message
        assert len(response.details) == 1
        assert response.details[0].context["required_role"] == "project_manager"
        assert response.details[0].context["user_role"] == "qa_engineer"
        assert response.tenant_id == "tenant-123"
        assert response.user_id == "user-456"
    
    def test_insufficient_permissions_minimal(self):
        """Test creating minimal insufficient permissions error."""
        response = AuthorizationErrorResponse.insufficient_permissions()
        
        assert response.code == ErrorCode.INSUFFICIENT_PERMISSIONS
        assert "Insufficient permissions" in response.message


class TestNotFoundErrorResponse:
    """Test NotFoundErrorResponse model."""
    
    def test_project_not_found_error(self):
        """Test creating project not found error."""
        response = NotFoundErrorResponse.resource_not_found(
            resource_type="project",
            resource_id="proj-123",
            path="/api/v1/projects/proj-123",
            method="GET",
            tenant_id="tenant-123"
        )
        
        assert response.code == ErrorCode.PROJECT_NOT_FOUND
        assert "Project with ID 'proj-123' not found" in response.message
        assert response.details[0].context["resource_type"] == "project"
        assert response.details[0].context["resource_id"] == "proj-123"
    
    def test_generic_resource_not_found(self):
        """Test creating generic resource not found error."""
        response = NotFoundErrorResponse.resource_not_found(
            resource_type="unknown_resource",
            resource_id="res-123"
        )
        
        assert response.code == ErrorCode.RESOURCE_NOT_FOUND
        assert "Unknown_Resource with ID 'res-123' not found" in response.message
    
    def test_resource_not_found_without_id(self):
        """Test creating resource not found error without ID."""
        response = NotFoundErrorResponse.resource_not_found(
            resource_type="project"
        )
        
        assert response.code == ErrorCode.PROJECT_NOT_FOUND
        assert "Project not found" in response.message
        assert "resource_id" not in response.details[0].context


class TestServerErrorResponse:
    """Test ServerErrorResponse model."""
    
    def test_internal_server_error(self):
        """Test creating internal server error."""
        response = ServerErrorResponse.internal_server_error(
            message="Unexpected error occurred",
            error_id="err-123",
            path="/api/v1/projects",
            request_id="req-456"
        )
        
        assert response.code == ErrorCode.INTERNAL_SERVER_ERROR
        assert response.message == "Unexpected error occurred"
        assert response.details[0].context["error_id"] == "err-123"
        assert response.request_id == "req-456"
    
    def test_database_error(self):
        """Test creating database error."""
        response = ServerErrorResponse.database_error(
            message="Connection failed",
            operation="create_project",
            tenant_id="tenant-123"
        )
        
        assert response.code == ErrorCode.DATABASE_ERROR
        assert response.message == "Connection failed"
        assert response.details[0].context["operation"] == "create_project"
        assert response.tenant_id == "tenant-123"


class TestErrorMessages:
    """Test error message utilities."""
    
    def test_get_error_message(self):
        """Test getting error messages."""
        message = get_error_message(ErrorCode.VALIDATION_ERROR)
        assert message == "Request validation failed"
        
        message = get_error_message(ErrorCode.INVALID_TOKEN)
        assert message == "Invalid or expired authentication token"
    
    def test_get_error_message_unknown_code(self):
        """Test getting message for unknown error code."""
        # Test with a string that doesn't exist in ERROR_MESSAGES
        # Since get_error_message expects an ErrorCode, we'll create a fake one
        fake_code = "UNKNOWN_ERROR_CODE"
        message = get_error_message(fake_code)
        assert message == "An error occurred"
    
    def test_error_messages_completeness(self):
        """Test that all error codes have corresponding messages."""
        for error_code in ErrorCode:
            assert error_code in ERROR_MESSAGES, f"Missing error message for {error_code}"
    
    def test_localization_support(self):
        """Test localization support (currently only English)."""
        message_en = get_error_message(ErrorCode.VALIDATION_ERROR, "en")
        message_default = get_error_message(ErrorCode.VALIDATION_ERROR)
        
        assert message_en == message_default
        
        # Test with unsupported locale (should still return English)
        message_es = get_error_message(ErrorCode.VALIDATION_ERROR, "es")
        assert message_es == message_default


class TestErrorResponseIntegration:
    """Integration tests for error response models."""
    
    def test_error_response_json_serialization(self):
        """Test that error responses serialize properly to JSON."""
        response = ValidationErrorResponse(
            message="Validation failed",
            details=[
                FieldError(
                    field="name",
                    message="Required field",
                    code=ErrorCode.MISSING_REQUIRED_FIELD
                )
            ],
            path="/api/v1/projects",
            tenant_id="tenant-123"
        )
        
        # Test that it can be serialized to dict (JSON-compatible)
        data = response.dict()
        
        assert data["error"] is True
        assert data["code"] == "VALIDATION_ERROR"
        assert data["message"] == "Validation failed"
        assert len(data["details"]) == 1
        assert data["details"][0]["field"] == "name"
        assert data["details"][0]["code"] == "MISSING_REQUIRED_FIELD"
        assert data["path"] == "/api/v1/projects"
        assert data["tenant_id"] == "tenant-123"
        assert isinstance(data["timestamp"], datetime)
    
    def test_error_response_consistency(self):
        """Test that all error response types have consistent structure."""
        responses = [
            ValidationErrorResponse(
                message="Validation failed",
                details=[FieldError(field="test", message="Test", code=ErrorCode.VALIDATION_ERROR)]
            ),
            AuthenticationErrorResponse.invalid_token(),
            AuthorizationErrorResponse.insufficient_permissions(),
            NotFoundErrorResponse.resource_not_found("project", "123"),
            ServerErrorResponse.internal_server_error()
        ]
        
        for response in responses:
            data = response.dict()
            
            # All responses should have these fields
            assert "error" in data
            assert "code" in data
            assert "message" in data
            assert "timestamp" in data
            
            # Error should always be True
            assert data["error"] is True
            
            # Code should be a string (enum value)
            assert isinstance(data["code"], str)
            
            # Message should be a non-empty string
            assert isinstance(data["message"], str)
            assert len(data["message"]) > 0
            
            # Timestamp should be a datetime
            assert isinstance(data["timestamp"], datetime)