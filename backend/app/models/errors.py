"""
Standardized error response models for the Qualix application.

This module provides consistent error response structures and error code constants
for all API endpoints, ensuring uniform error handling across the application.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List, Union
from pydantic import BaseModel, Field


class ErrorCode(str, Enum):
    """
    Enumeration of standardized error codes used throughout the application.
    
    These codes provide consistent error identification and can be used by
    client applications for programmatic error handling.
    """
    # Validation Errors (4xx)
    VALIDATION_ERROR = "VALIDATION_ERROR"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    INVALID_FIELD_FORMAT = "INVALID_FIELD_FORMAT"
    FIELD_LENGTH_VIOLATION = "FIELD_LENGTH_VIOLATION"
    INVALID_ENUM_VALUE = "INVALID_ENUM_VALUE"
    DUPLICATE_VALUE = "DUPLICATE_VALUE"
    
    # Authentication Errors (401)
    AUTHENTICATION_REQUIRED = "AUTHENTICATION_REQUIRED"
    INVALID_TOKEN = "INVALID_TOKEN"
    EXPIRED_TOKEN = "EXPIRED_TOKEN"
    TOKEN_VERIFICATION_FAILED = "TOKEN_VERIFICATION_FAILED"
    MISSING_AUTH_HEADER = "MISSING_AUTH_HEADER"
    
    # Authorization Errors (403)
    INSUFFICIENT_PERMISSIONS = "INSUFFICIENT_PERMISSIONS"
    ROLE_REQUIRED = "ROLE_REQUIRED"
    TENANT_ACCESS_DENIED = "TENANT_ACCESS_DENIED"
    RESOURCE_ACCESS_DENIED = "RESOURCE_ACCESS_DENIED"
    OPERATION_NOT_ALLOWED = "OPERATION_NOT_ALLOWED"
    
    # Resource Errors (404)
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    PROJECT_NOT_FOUND = "PROJECT_NOT_FOUND"
    USER_STORY_NOT_FOUND = "USER_STORY_NOT_FOUND"
    TEST_CASE_NOT_FOUND = "TEST_CASE_NOT_FOUND"
    TENANT_NOT_FOUND = "TENANT_NOT_FOUND"
    
    # Conflict Errors (409)
    RESOURCE_CONFLICT = "RESOURCE_CONFLICT"
    DUPLICATE_RESOURCE = "DUPLICATE_RESOURCE"
    CONCURRENT_MODIFICATION = "CONCURRENT_MODIFICATION"
    
    # Server Errors (5xx)
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"
    DATABASE_ERROR = "DATABASE_ERROR"
    EXTERNAL_SERVICE_ERROR = "EXTERNAL_SERVICE_ERROR"
    CONFIGURATION_ERROR = "CONFIGURATION_ERROR"
    TIMEOUT_ERROR = "TIMEOUT_ERROR"


class ErrorSeverity(str, Enum):
    """
    Enumeration of error severity levels for logging and monitoring.
    """
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FieldError(BaseModel):
    """
    Model for field-specific validation errors.
    
    This model provides detailed information about validation failures
    for specific fields in request data.
    """
    field: str = Field(..., description="Name of the field that failed validation")
    message: str = Field(..., description="Human-readable error message for the field")
    code: ErrorCode = Field(..., description="Specific error code for the field validation failure")
    value: Optional[Any] = Field(None, description="The invalid value that was provided")
    
    class Config:
        """Pydantic configuration for field error."""
        use_enum_values = True


class ErrorDetail(BaseModel):
    """
    Model for detailed error information.
    
    This model provides comprehensive error details including context
    and additional information for debugging and user feedback.
    """
    code: ErrorCode = Field(..., description="Specific error code identifying the error type")
    message: str = Field(..., description="Human-readable error message")
    field: Optional[str] = Field(None, description="Field name if error is field-specific")
    value: Optional[Any] = Field(None, description="Invalid value if applicable")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context information")
    
    class Config:
        """Pydantic configuration for error detail."""
        use_enum_values = True


class ErrorResponse(BaseModel):
    """
    Standardized error response model for all API endpoints.
    
    This model provides a consistent structure for error responses across
    the entire application, including detailed error information and metadata.
    """
    error: bool = Field(True, description="Always true to indicate this is an error response")
    code: ErrorCode = Field(..., description="Primary error code identifying the error type")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Union[List[ErrorDetail], List[FieldError], Dict[str, Any]]] = Field(
        None, 
        description="Detailed error information, field errors, or additional context"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow, 
        description="Timestamp when the error occurred"
    )
    path: Optional[str] = Field(None, description="API endpoint path where the error occurred")
    method: Optional[str] = Field(None, description="HTTP method used when the error occurred")
    request_id: Optional[str] = Field(None, description="Unique request identifier for tracking")
    tenant_id: Optional[str] = Field(None, description="Tenant ID if applicable (for audit purposes)")
    user_id: Optional[str] = Field(None, description="User ID if applicable (for audit purposes)")
    
    class Config:
        """Pydantic configuration for error response."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class ValidationErrorResponse(ErrorResponse):
    """
    Specialized error response for validation errors (422).
    
    This model extends the base error response with specific support
    for field-level validation errors from Pydantic models.
    """
    code: ErrorCode = Field(ErrorCode.VALIDATION_ERROR, description="Always VALIDATION_ERROR for this response type")
    details: List[FieldError] = Field(..., description="List of field-specific validation errors")
    
    @classmethod
    def from_pydantic_error(
        cls, 
        validation_error: Exception, 
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> "ValidationErrorResponse":
        """
        Create a ValidationErrorResponse from a Pydantic validation error.
        
        Args:
            validation_error: The Pydantic validation error
            path: API endpoint path
            method: HTTP method
            request_id: Unique request identifier
            tenant_id: Tenant ID for audit
            user_id: User ID for audit
            
        Returns:
            ValidationErrorResponse with formatted field errors
        """
        field_errors = []
        
        # Handle Pydantic V2 validation errors
        if hasattr(validation_error, 'errors'):
            for error in validation_error.errors():
                field_name = '.'.join(str(loc) for loc in error.get('loc', []))
                error_type = error.get('type', 'validation_error')
                error_msg = error.get('msg', 'Validation failed')
                error_input = error.get('input')
                
                # Map Pydantic error types to our error codes
                error_code = cls._map_pydantic_error_type(error_type)
                
                field_errors.append(FieldError(
                    field=field_name,
                    message=error_msg,
                    code=error_code,
                    value=error_input
                ))
        else:
            # Fallback for other validation errors
            field_errors.append(FieldError(
                field="unknown",
                message=str(validation_error),
                code=ErrorCode.VALIDATION_ERROR,
                value=None
            ))
        
        return cls(
            message=f"Request validation failed with {len(field_errors)} error(s)",
            details=field_errors,
            path=path,
            method=method,
            request_id=request_id,
            tenant_id=tenant_id,
            user_id=user_id
        )
    
    @staticmethod
    def _map_pydantic_error_type(pydantic_error_type: str) -> ErrorCode:
        """
        Map Pydantic error types to our standardized error codes.
        
        Args:
            pydantic_error_type: The Pydantic error type string
            
        Returns:
            Corresponding ErrorCode enum value
        """
        error_mapping = {
            'missing': ErrorCode.MISSING_REQUIRED_FIELD,
            'value_error': ErrorCode.INVALID_FIELD_FORMAT,
            'type_error': ErrorCode.INVALID_FIELD_FORMAT,
            'string_too_short': ErrorCode.FIELD_LENGTH_VIOLATION,
            'string_too_long': ErrorCode.FIELD_LENGTH_VIOLATION,
            'enum': ErrorCode.INVALID_ENUM_VALUE,
            'literal_error': ErrorCode.INVALID_ENUM_VALUE,
        }
        
        return error_mapping.get(pydantic_error_type, ErrorCode.VALIDATION_ERROR)


class AuthenticationErrorResponse(ErrorResponse):
    """
    Specialized error response for authentication errors (401).
    """
    code: ErrorCode = Field(..., description="Authentication-specific error code")
    
    @classmethod
    def invalid_token(
        cls,
        message: str = "Invalid or expired authentication token",
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None
    ) -> "AuthenticationErrorResponse":
        """Create an invalid token error response."""
        return cls(
            code=ErrorCode.INVALID_TOKEN,
            message=message,
            path=path,
            method=method,
            request_id=request_id
        )
    
    @classmethod
    def missing_token(
        cls,
        message: str = "Authentication token is required",
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None
    ) -> "AuthenticationErrorResponse":
        """Create a missing token error response."""
        return cls(
            code=ErrorCode.MISSING_AUTH_HEADER,
            message=message,
            path=path,
            method=method,
            request_id=request_id
        )


class AuthorizationErrorResponse(ErrorResponse):
    """
    Specialized error response for authorization errors (403).
    """
    code: ErrorCode = Field(..., description="Authorization-specific error code")
    
    @classmethod
    def insufficient_permissions(
        cls,
        required_role: Optional[str] = None,
        user_role: Optional[str] = None,
        resource_type: Optional[str] = None,
        action: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> "AuthorizationErrorResponse":
        """Create an insufficient permissions error response."""
        context = {}
        if required_role:
            context["required_role"] = required_role
        if user_role:
            context["user_role"] = user_role
        if resource_type:
            context["resource_type"] = resource_type
        if action:
            context["action"] = action
        
        message = "Insufficient permissions to perform this operation"
        if required_role and user_role:
            message = f"Role '{required_role}' required, but user has role '{user_role}'"
        
        return cls(
            code=ErrorCode.INSUFFICIENT_PERMISSIONS,
            message=message,
            details=[ErrorDetail(
                code=ErrorCode.INSUFFICIENT_PERMISSIONS,
                message=message,
                context=context if context else None
            )],
            path=path,
            method=method,
            request_id=request_id,
            tenant_id=tenant_id,
            user_id=user_id
        )


class NotFoundErrorResponse(ErrorResponse):
    """
    Specialized error response for resource not found errors (404).
    """
    code: ErrorCode = Field(..., description="Resource-specific not found error code")
    
    @classmethod
    def resource_not_found(
        cls,
        resource_type: str,
        resource_id: Optional[str] = None,
        message: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> "NotFoundErrorResponse":
        """Create a resource not found error response."""
        # Map resource types to specific error codes
        resource_error_codes = {
            "project": ErrorCode.PROJECT_NOT_FOUND,
            "user_story": ErrorCode.USER_STORY_NOT_FOUND,
            "test_case": ErrorCode.TEST_CASE_NOT_FOUND,
            "tenant": ErrorCode.TENANT_NOT_FOUND,
        }
        
        error_code = resource_error_codes.get(resource_type.lower(), ErrorCode.RESOURCE_NOT_FOUND)
        
        if not message:
            if resource_id:
                message = f"{resource_type.title()} with ID '{resource_id}' not found"
            else:
                message = f"{resource_type.title()} not found"
        
        return cls(
            code=error_code,
            message=message,
            details=[ErrorDetail(
                code=error_code,
                message=message,
                context={
                    "resource_type": resource_type,
                    "resource_id": resource_id
                } if resource_id else {"resource_type": resource_type}
            )],
            path=path,
            method=method,
            request_id=request_id,
            tenant_id=tenant_id,
            user_id=user_id
        )


class ServerErrorResponse(ErrorResponse):
    """
    Specialized error response for server errors (5xx).
    """
    code: ErrorCode = Field(..., description="Server-specific error code")
    
    @classmethod
    def internal_server_error(
        cls,
        message: str = "An internal server error occurred",
        error_id: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> "ServerErrorResponse":
        """Create an internal server error response."""
        context = {}
        if error_id:
            context["error_id"] = error_id
        
        return cls(
            code=ErrorCode.INTERNAL_SERVER_ERROR,
            message=message,
            details=[ErrorDetail(
                code=ErrorCode.INTERNAL_SERVER_ERROR,
                message=message,
                context=context if context else None
            )],
            path=path,
            method=method,
            request_id=request_id,
            tenant_id=tenant_id,
            user_id=user_id
        )
    
    @classmethod
    def database_error(
        cls,
        message: str = "Database operation failed",
        operation: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None,
        request_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> "ServerErrorResponse":
        """Create a database error response."""
        context = {}
        if operation:
            context["operation"] = operation
        
        return cls(
            code=ErrorCode.DATABASE_ERROR,
            message=message,
            details=[ErrorDetail(
                code=ErrorCode.DATABASE_ERROR,
                message=message,
                context=context if context else None
            )],
            path=path,
            method=method,
            request_id=request_id,
            tenant_id=tenant_id,
            user_id=user_id
        )


# Error message templates for localization support
ERROR_MESSAGES = {
    ErrorCode.VALIDATION_ERROR: "Request validation failed",
    ErrorCode.MISSING_REQUIRED_FIELD: "Required field is missing",
    ErrorCode.INVALID_FIELD_FORMAT: "Field format is invalid",
    ErrorCode.FIELD_LENGTH_VIOLATION: "Field length constraint violated",
    ErrorCode.INVALID_ENUM_VALUE: "Invalid enum value provided",
    ErrorCode.DUPLICATE_VALUE: "Duplicate value not allowed",
    
    ErrorCode.AUTHENTICATION_REQUIRED: "Authentication is required",
    ErrorCode.INVALID_TOKEN: "Invalid or expired authentication token",
    ErrorCode.EXPIRED_TOKEN: "Authentication token has expired",
    ErrorCode.TOKEN_VERIFICATION_FAILED: "Token verification failed",
    ErrorCode.MISSING_AUTH_HEADER: "Authentication header is missing",
    
    ErrorCode.INSUFFICIENT_PERMISSIONS: "Insufficient permissions to perform this operation",
    ErrorCode.ROLE_REQUIRED: "Required role not found",
    ErrorCode.TENANT_ACCESS_DENIED: "Access denied for this tenant",
    ErrorCode.RESOURCE_ACCESS_DENIED: "Access denied for this resource",
    ErrorCode.OPERATION_NOT_ALLOWED: "Operation not allowed",
    
    ErrorCode.RESOURCE_NOT_FOUND: "Resource not found",
    ErrorCode.PROJECT_NOT_FOUND: "Project not found",
    ErrorCode.USER_STORY_NOT_FOUND: "User story not found",
    ErrorCode.TEST_CASE_NOT_FOUND: "Test case not found",
    ErrorCode.TENANT_NOT_FOUND: "Tenant not found",
    
    ErrorCode.RESOURCE_CONFLICT: "Resource conflict",
    ErrorCode.DUPLICATE_RESOURCE: "Duplicate resource",
    ErrorCode.CONCURRENT_MODIFICATION: "Concurrent modification detected",
    
    ErrorCode.INTERNAL_SERVER_ERROR: "An internal server error occurred",
    ErrorCode.DATABASE_ERROR: "Database operation failed",
    ErrorCode.EXTERNAL_SERVICE_ERROR: "External service error",
    ErrorCode.CONFIGURATION_ERROR: "Configuration error",
    ErrorCode.TIMEOUT_ERROR: "Operation timed out",
}


def get_error_message(error_code: ErrorCode, locale: str = "en") -> str:
    """
    Get localized error message for an error code.
    
    Args:
        error_code: The error code to get message for
        locale: Language locale (currently only 'en' supported)
        
    Returns:
        Localized error message
    """
    # For now, only English is supported
    # In the future, this could load messages from locale files
    return ERROR_MESSAGES.get(error_code, "An error occurred")