"""
Comprehensive logging utilities for audit and debugging.

This module provides structured logging capabilities for the Qualix application,
including audit logging for security-sensitive operations and performance logging
for database operations.
"""

import logging
import json
import time
import uuid
from datetime import datetime
from typing import Optional, Dict, Any, Union
from functools import wraps
from contextlib import contextmanager

from ..models.errors import ErrorCode, ErrorSeverity


class StructuredLogger:
    """
    Structured logger that provides consistent logging format across the application.
    
    This logger ensures all log entries include standard fields like timestamp,
    request_id, tenant_id, user_id, and operation context for better debugging
    and audit trail capabilities.
    """
    
    def __init__(self, name: str):
        """
        Initialize the structured logger.
        
        Args:
            name: Logger name (typically __name__ from the calling module)
        """
        self.logger = logging.getLogger(name)
        self._request_context = {}
    
    def set_request_context(
        self,
        request_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        user_role: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None
    ):
        """
        Set request context that will be included in all log entries.
        
        Args:
            request_id: Unique request identifier
            tenant_id: Tenant ID for multi-tenant isolation
            user_id: Authenticated user ID
            user_role: User's role in the system
            path: API endpoint path
            method: HTTP method
        """
        self._request_context = {
            "request_id": request_id or str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "user_id": user_id,
            "user_role": user_role,
            "path": path,
            "method": method,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def clear_request_context(self):
        """Clear the current request context."""
        self._request_context = {}
    
    def _format_log_entry(
        self,
        level: str,
        message: str,
        operation: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        duration_ms: Optional[float] = None,
        error_code: Optional[ErrorCode] = None,
        error_severity: Optional[ErrorSeverity] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format a structured log entry with consistent fields.
        
        Args:
            level: Log level (INFO, WARNING, ERROR, etc.)
            message: Human-readable log message
            operation: Operation being performed (create, read, update, delete)
            resource_type: Type of resource being operated on
            resource_id: ID of the specific resource
            duration_ms: Operation duration in milliseconds
            error_code: Standardized error code if applicable
            error_severity: Error severity level
            extra_data: Additional context data
            
        Returns:
            Structured log entry as dictionary
        """
        log_entry = {
            "level": level,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            **self._request_context
        }
        
        if operation:
            log_entry["operation"] = operation
        if resource_type:
            log_entry["resource_type"] = resource_type
        if resource_id:
            log_entry["resource_id"] = resource_id
        if duration_ms is not None:
            log_entry["duration_ms"] = round(duration_ms, 2)
        if error_code:
            log_entry["error_code"] = error_code.value if hasattr(error_code, 'value') else str(error_code)
        if error_severity:
            log_entry["error_severity"] = error_severity.value if hasattr(error_severity, 'value') else str(error_severity)
        if extra_data:
            log_entry["extra"] = extra_data
        
        return log_entry
    
    def info(
        self,
        message: str,
        operation: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        duration_ms: Optional[float] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        """Log an info-level message with structured data."""
        log_entry = self._format_log_entry(
            level="INFO",
            message=message,
            operation=operation,
            resource_type=resource_type,
            resource_id=resource_id,
            duration_ms=duration_ms,
            extra_data=extra_data
        )
        self.logger.info(json.dumps(log_entry))
    
    def warning(
        self,
        message: str,
        operation: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        error_code: Optional[ErrorCode] = None,
        error_severity: Optional[ErrorSeverity] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        """Log a warning-level message with structured data."""
        log_entry = self._format_log_entry(
            level="WARNING",
            message=message,
            operation=operation,
            resource_type=resource_type,
            resource_id=resource_id,
            error_code=error_code,
            error_severity=error_severity or ErrorSeverity.MEDIUM,
            extra_data=extra_data
        )
        self.logger.warning(json.dumps(log_entry))
    
    def error(
        self,
        message: str,
        operation: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        duration_ms: Optional[float] = None,
        error_code: Optional[ErrorCode] = None,
        error_severity: Optional[ErrorSeverity] = None,
        exception: Optional[Exception] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        """Log an error-level message with structured data."""
        if exception:
            if not extra_data:
                extra_data = {}
            extra_data["exception_type"] = type(exception).__name__
            extra_data["exception_message"] = str(exception)
        
        log_entry = self._format_log_entry(
            level="ERROR",
            message=message,
            operation=operation,
            resource_type=resource_type,
            resource_id=resource_id,
            duration_ms=duration_ms,
            error_code=error_code,
            error_severity=error_severity or ErrorSeverity.HIGH,
            extra_data=extra_data
        )
        self.logger.error(json.dumps(log_entry))
    
    def debug(
        self,
        message: str,
        operation: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        duration_ms: Optional[float] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        """Log a debug-level message with structured data."""
        log_entry = self._format_log_entry(
            level="DEBUG",
            message=message,
            operation=operation,
            resource_type=resource_type,
            resource_id=resource_id,
            duration_ms=duration_ms,
            extra_data=extra_data
        )
        self.logger.debug(json.dumps(log_entry))


class AuditLogger:
    """
    Specialized logger for audit trail of security-sensitive operations.
    
    This logger captures all CRUD operations on resources with full context
    for compliance and security monitoring purposes.
    """
    
    def __init__(self):
        """Initialize the audit logger."""
        self.logger = StructuredLogger("qualix.audit")
    
    def set_request_context(self, **kwargs):
        """Set request context for audit logging."""
        self.logger.set_request_context(**kwargs)
    
    def clear_request_context(self):
        """Clear request context."""
        self.logger.clear_request_context()
    
    def log_operation(
        self,
        operation: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        success: bool = True,
        error_code: Optional[ErrorCode] = None,
        changes: Optional[Dict[str, Any]] = None,
        reason: Optional[str] = None,
        duration_ms: Optional[float] = None
    ):
        """
        Log an audit trail entry for a resource operation.
        
        Args:
            operation: Operation performed (create, read, update, delete, archive)
            resource_type: Type of resource (project, user_story, test_case)
            resource_id: ID of the resource if applicable
            success: Whether the operation succeeded
            error_code: Error code if operation failed
            changes: Dictionary of field changes for update operations
            reason: Reason for the operation (e.g., "user requested deletion")
            duration_ms: Operation duration in milliseconds
        """
        message = f"{operation.upper()} {resource_type}"
        if resource_id:
            message += f" {resource_id}"
        message += " - SUCCESS" if success else " - FAILED"
        
        extra_data = {
            "success": success,
            "audit_type": "resource_operation"
        }
        
        if changes:
            extra_data["changes"] = changes
        if reason:
            extra_data["reason"] = reason
        
        if success:
            self.logger.info(
                message=message,
                operation=operation,
                resource_type=resource_type,
                resource_id=resource_id,
                duration_ms=duration_ms,
                extra_data=extra_data
            )
        else:
            self.logger.warning(
                message=message,
                operation=operation,
                resource_type=resource_type,
                resource_id=resource_id,
                error_code=error_code,
                error_severity=ErrorSeverity.HIGH,
                extra_data=extra_data
            )
    
    def log_authentication(
        self,
        success: bool,
        user_id: Optional[str] = None,
        error_code: Optional[ErrorCode] = None,
        reason: Optional[str] = None
    ):
        """
        Log authentication attempts.
        
        Args:
            success: Whether authentication succeeded
            user_id: User ID if authentication succeeded
            error_code: Error code if authentication failed
            reason: Reason for failure
        """
        message = "Authentication " + ("SUCCESS" if success else "FAILED")
        
        extra_data = {
            "success": success,
            "audit_type": "authentication"
        }
        
        if reason:
            extra_data["reason"] = reason
        
        if success:
            self.logger.info(
                message=message,
                operation="authenticate",
                resource_type="user",
                resource_id=user_id,
                extra_data=extra_data
            )
        else:
            self.logger.warning(
                message=message,
                operation="authenticate",
                resource_type="user",
                error_code=error_code,
                error_severity=ErrorSeverity.HIGH,
                extra_data=extra_data
            )
    
    def log_authorization(
        self,
        success: bool,
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        required_role: Optional[str] = None,
        user_role: Optional[str] = None,
        error_code: Optional[ErrorCode] = None,
        reason: Optional[str] = None
    ):
        """
        Log authorization checks.
        
        Args:
            success: Whether authorization succeeded
            action: Action being authorized (read, create, update, delete)
            resource_type: Type of resource being accessed
            resource_id: ID of specific resource
            required_role: Role required for the action
            user_role: User's actual role
            error_code: Error code if authorization failed
            reason: Reason for failure
        """
        message = f"Authorization for {action} {resource_type}"
        if resource_id:
            message += f" {resource_id}"
        message += " - SUCCESS" if success else " - FAILED"
        
        extra_data = {
            "success": success,
            "audit_type": "authorization",
            "action": action
        }
        
        if required_role:
            extra_data["required_role"] = required_role
        if user_role:
            extra_data["user_role"] = user_role
        if reason:
            extra_data["reason"] = reason
        
        if success:
            self.logger.info(
                message=message,
                operation="authorize",
                resource_type=resource_type,
                resource_id=resource_id,
                extra_data=extra_data
            )
        else:
            self.logger.warning(
                message=message,
                operation="authorize",
                resource_type=resource_type,
                resource_id=resource_id,
                error_code=error_code,
                error_severity=ErrorSeverity.HIGH,
                extra_data=extra_data
            )


class PerformanceLogger:
    """
    Specialized logger for performance monitoring of database operations.
    
    This logger tracks operation durations and can identify slow queries
    or performance bottlenecks in the application.
    """
    
    def __init__(self):
        """Initialize the performance logger."""
        self.logger = StructuredLogger("qualix.performance")
    
    def set_request_context(self, **kwargs):
        """Set request context for performance logging."""
        self.logger.set_request_context(**kwargs)
    
    def clear_request_context(self):
        """Clear request context."""
        self.logger.clear_request_context()
    
    @contextmanager
    def log_database_operation(
        self,
        operation: str,
        collection: str,
        document_id: Optional[str] = None,
        query_params: Optional[Dict[str, Any]] = None
    ):
        """
        Context manager to log database operation performance.
        
        Args:
            operation: Database operation (create, read, update, delete, query)
            collection: Firestore collection name
            document_id: Document ID if applicable
            query_params: Query parameters for read operations
            
        Usage:
            with perf_logger.log_database_operation("read", "projects", "proj-123"):
                result = db.collection("projects").document("proj-123").get()
        """
        start_time = time.time()
        operation_id = str(uuid.uuid4())
        
        # Log operation start
        extra_data = {
            "operation_id": operation_id,
            "collection": collection,
            "phase": "start"
        }
        
        if document_id:
            extra_data["document_id"] = document_id
        if query_params:
            extra_data["query_params"] = query_params
        
        self.logger.debug(
            message=f"Starting database {operation} on {collection}",
            operation=operation,
            resource_type="database",
            extra_data=extra_data
        )
        
        try:
            yield
            
            # Log successful completion
            duration_ms = (time.time() - start_time) * 1000
            
            extra_data["phase"] = "complete"
            extra_data["success"] = True
            
            # Determine log level based on duration
            if duration_ms > 5000:  # > 5 seconds
                log_level = "warning"
                message = f"SLOW database {operation} on {collection} took {duration_ms:.2f}ms"
            elif duration_ms > 1000:  # > 1 second
                log_level = "info"
                message = f"Database {operation} on {collection} took {duration_ms:.2f}ms"
            else:
                log_level = "debug"
                message = f"Database {operation} on {collection} completed"
            
            getattr(self.logger, log_level)(
                message=message,
                operation=operation,
                resource_type="database",
                duration_ms=duration_ms,
                extra_data=extra_data
            )
            
        except Exception as e:
            # Log operation failure
            duration_ms = (time.time() - start_time) * 1000
            
            extra_data["phase"] = "error"
            extra_data["success"] = False
            
            self.logger.error(
                message=f"Database {operation} on {collection} failed after {duration_ms:.2f}ms",
                operation=operation,
                resource_type="database",
                duration_ms=duration_ms,
                error_code=ErrorCode.DATABASE_ERROR,
                error_severity=ErrorSeverity.HIGH,
                exception=e,
                extra_data=extra_data
            )
            raise


def log_function_call(
    operation: Optional[str] = None,
    resource_type: Optional[str] = None,
    include_args: bool = False,
    include_result: bool = False
):
    """
    Decorator to automatically log function calls with performance metrics.
    
    Args:
        operation: Operation being performed (defaults to function name)
        resource_type: Type of resource being operated on
        include_args: Whether to include function arguments in logs
        include_result: Whether to include function result in logs
        
    Usage:
        @log_function_call(operation="create", resource_type="project")
        async def create_project(self, project_data, tenant_id, user_id):
            # function implementation
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            logger = StructuredLogger(func.__module__)
            start_time = time.time()
            
            func_operation = operation or func.__name__
            
            extra_data = {
                "function": func.__name__,
                "module": func.__module__
            }
            
            if include_args:
                # Be careful not to log sensitive data
                safe_args = []
                for arg in args[1:]:  # Skip 'self' parameter
                    if hasattr(arg, 'dict'):  # Pydantic model
                        safe_args.append(arg.dict())
                    else:
                        safe_args.append(str(arg)[:100])  # Truncate long strings
                
                safe_kwargs = {k: str(v)[:100] for k, v in kwargs.items() 
                              if not k.lower().endswith(('password', 'token', 'secret'))}
                
                extra_data["args"] = safe_args
                extra_data["kwargs"] = safe_kwargs
            
            logger.debug(
                message=f"Starting {func_operation}",
                operation=func_operation,
                resource_type=resource_type,
                extra_data=extra_data
            )
            
            try:
                result = await func(*args, **kwargs)
                
                duration_ms = (time.time() - start_time) * 1000
                
                if include_result and result:
                    if hasattr(result, 'dict'):  # Pydantic model
                        extra_data["result"] = result.dict()
                    else:
                        extra_data["result"] = str(result)[:200]  # Truncate
                
                logger.info(
                    message=f"Completed {func_operation}",
                    operation=func_operation,
                    resource_type=resource_type,
                    duration_ms=duration_ms,
                    extra_data=extra_data
                )
                
                return result
                
            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000
                
                logger.error(
                    message=f"Failed {func_operation}",
                    operation=func_operation,
                    resource_type=resource_type,
                    duration_ms=duration_ms,
                    error_code=ErrorCode.INTERNAL_SERVER_ERROR,
                    error_severity=ErrorSeverity.HIGH,
                    exception=e,
                    extra_data=extra_data
                )
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            logger = StructuredLogger(func.__module__)
            start_time = time.time()
            
            func_operation = operation or func.__name__
            
            extra_data = {
                "function": func.__name__,
                "module": func.__module__
            }
            
            logger.debug(
                message=f"Starting {func_operation}",
                operation=func_operation,
                resource_type=resource_type,
                extra_data=extra_data
            )
            
            try:
                result = func(*args, **kwargs)
                
                duration_ms = (time.time() - start_time) * 1000
                
                logger.info(
                    message=f"Completed {func_operation}",
                    operation=func_operation,
                    resource_type=resource_type,
                    duration_ms=duration_ms,
                    extra_data=extra_data
                )
                
                return result
                
            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000
                
                logger.error(
                    message=f"Failed {func_operation}",
                    operation=func_operation,
                    resource_type=resource_type,
                    duration_ms=duration_ms,
                    error_code=ErrorCode.INTERNAL_SERVER_ERROR,
                    error_severity=ErrorSeverity.HIGH,
                    exception=e,
                    extra_data=extra_data
                )
                raise
        
        # Return appropriate wrapper based on whether function is async
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


# Global logger instances
audit_logger = AuditLogger()
performance_logger = PerformanceLogger()


def get_structured_logger(name: str) -> StructuredLogger:
    """
    Get a structured logger instance for a module.
    
    Args:
        name: Logger name (typically __name__ from the calling module)
        
    Returns:
        StructuredLogger instance
    """
    return StructuredLogger(name)