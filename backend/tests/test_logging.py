"""
Unit tests for comprehensive logging utilities.

This module tests the structured logging, audit logging, and performance logging
functionality to ensure proper logging behavior across the application.
"""

import pytest
import json
import time
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from contextlib import contextmanager

from backend.app.utils.logging import (
    StructuredLogger,
    AuditLogger,
    PerformanceLogger,
    get_structured_logger,
    log_function_call,
    audit_logger,
    performance_logger
)
from backend.app.models.errors import ErrorCode, ErrorSeverity


class TestStructuredLogger:
    """Test StructuredLogger functionality."""
    
    def test_logger_initialization(self):
        """Test logger initialization."""
        logger = StructuredLogger("test.module")
        assert logger.logger.name == "test.module"
        assert logger._request_context == {}
    
    def test_set_request_context(self):
        """Test setting request context."""
        logger = StructuredLogger("test.module")
        
        logger.set_request_context(
            request_id="req-123",
            tenant_id="tenant-456",
            user_id="user-789",
            user_role="project_manager",
            path="/api/v1/projects",
            method="POST"
        )
        
        context = logger._request_context
        assert context["request_id"] == "req-123"
        assert context["tenant_id"] == "tenant-456"
        assert context["user_id"] == "user-789"
        assert context["user_role"] == "project_manager"
        assert context["path"] == "/api/v1/projects"
        assert context["method"] == "POST"
        assert "timestamp" in context
        assert isinstance(context["timestamp"], str)
    
    def test_clear_request_context(self):
        """Test clearing request context."""
        logger = StructuredLogger("test.module")
        
        logger.set_request_context(tenant_id="tenant-123")
        assert logger._request_context != {}
        
        logger.clear_request_context()
        assert logger._request_context == {}
    
    def test_format_log_entry(self):
        """Test log entry formatting."""
        logger = StructuredLogger("test.module")
        logger.set_request_context(
            request_id="req-123",
            tenant_id="tenant-456"
        )
        
        log_entry = logger._format_log_entry(
            level="INFO",
            message="Test message",
            operation="create",
            resource_type="project",
            resource_id="proj-123",
            duration_ms=150.5,
            error_code=ErrorCode.VALIDATION_ERROR,
            error_severity=ErrorSeverity.MEDIUM,
            extra_data={"key": "value"}
        )
        
        assert log_entry["level"] == "INFO"
        assert log_entry["message"] == "Test message"
        assert log_entry["operation"] == "create"
        assert log_entry["resource_type"] == "project"
        assert log_entry["resource_id"] == "proj-123"
        assert log_entry["duration_ms"] == 150.5
        assert log_entry["error_code"] == "VALIDATION_ERROR"
        assert log_entry["error_severity"] == "medium"
        assert log_entry["extra"] == {"key": "value"}
        assert log_entry["request_id"] == "req-123"
        assert log_entry["tenant_id"] == "tenant-456"
        assert "timestamp" in log_entry
    
    @patch('logging.getLogger')
    def test_info_logging(self, mock_get_logger):
        """Test info level logging."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        logger = StructuredLogger("test.module")
        logger.info(
            message="Test info message",
            operation="read",
            resource_type="project",
            resource_id="proj-123",
            duration_ms=100.0,
            extra_data={"test": "data"}
        )
        
        # Verify logger.info was called
        mock_logger.info.assert_called_once()
        
        # Parse the logged JSON to verify structure
        logged_json = mock_logger.info.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert log_data["level"] == "INFO"
        assert log_data["message"] == "Test info message"
        assert log_data["operation"] == "read"
        assert log_data["resource_type"] == "project"
        assert log_data["resource_id"] == "proj-123"
        assert log_data["duration_ms"] == 100.0
        assert log_data["extra"] == {"test": "data"}
    
    @patch('logging.getLogger')
    def test_error_logging_with_exception(self, mock_get_logger):
        """Test error level logging with exception."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        logger = StructuredLogger("test.module")
        test_exception = ValueError("Test error")
        
        logger.error(
            message="Test error message",
            operation="create",
            resource_type="project",
            error_code=ErrorCode.DATABASE_ERROR,
            error_severity=ErrorSeverity.HIGH,
            exception=test_exception
        )
        
        # Verify logger.error was called
        mock_logger.error.assert_called_once()
        
        # Parse the logged JSON to verify structure
        logged_json = mock_logger.error.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert log_data["level"] == "ERROR"
        assert log_data["message"] == "Test error message"
        assert log_data["error_code"] == "DATABASE_ERROR"
        assert log_data["error_severity"] == "high"
        assert log_data["extra"]["exception_type"] == "ValueError"
        assert log_data["extra"]["exception_message"] == "Test error"


class TestAuditLogger:
    """Test AuditLogger functionality."""
    
    def test_audit_logger_initialization(self):
        """Test audit logger initialization."""
        audit_log = AuditLogger()
        assert audit_log.logger.logger.name == "qualix.audit"
    
    @patch('logging.getLogger')
    def test_log_operation_success(self, mock_get_logger):
        """Test logging successful operations."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        audit_log = AuditLogger()
        audit_log.set_request_context(
            tenant_id="tenant-123",
            user_id="user-456"
        )
        
        audit_log.log_operation(
            operation="create",
            resource_type="project",
            resource_id="proj-123",
            success=True,
            changes={"name": {"old": None, "new": "Test Project"}},
            reason="User requested creation",
            duration_ms=250.0
        )
        
        # Verify info logging was called for successful operation
        mock_logger.info.assert_called_once()
        
        # Parse the logged JSON
        logged_json = mock_logger.info.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert "CREATE project proj-123 - SUCCESS" in log_data["message"]
        assert log_data["operation"] == "create"
        assert log_data["resource_type"] == "project"
        assert log_data["resource_id"] == "proj-123"
        assert log_data["duration_ms"] == 250.0
        assert log_data["extra"]["success"] is True
        assert log_data["extra"]["audit_type"] == "resource_operation"
        assert log_data["extra"]["changes"] == {"name": {"old": None, "new": "Test Project"}}
        assert log_data["extra"]["reason"] == "User requested creation"
    
    @patch('logging.getLogger')
    def test_log_operation_failure(self, mock_get_logger):
        """Test logging failed operations."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        audit_log = AuditLogger()
        audit_log.log_operation(
            operation="delete",
            resource_type="project",
            resource_id="proj-123",
            success=False,
            error_code=ErrorCode.INSUFFICIENT_PERMISSIONS,
            reason="User lacks delete permissions"
        )
        
        # Verify warning logging was called for failed operation
        mock_logger.warning.assert_called_once()
        
        # Parse the logged JSON
        logged_json = mock_logger.warning.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert "DELETE project proj-123 - FAILED" in log_data["message"]
        assert log_data["error_code"] == "INSUFFICIENT_PERMISSIONS"
        assert log_data["error_severity"] == "high"
        assert log_data["extra"]["success"] is False
        assert log_data["extra"]["reason"] == "User lacks delete permissions"
    
    @patch('logging.getLogger')
    def test_log_authentication_success(self, mock_get_logger):
        """Test logging successful authentication."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        audit_log = AuditLogger()
        audit_log.log_authentication(
            success=True,
            user_id="user-123"
        )
        
        mock_logger.info.assert_called_once()
        
        logged_json = mock_logger.info.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert "Authentication SUCCESS" in log_data["message"]
        assert log_data["operation"] == "authenticate"
        assert log_data["resource_type"] == "user"
        assert log_data["resource_id"] == "user-123"
        assert log_data["extra"]["success"] is True
        assert log_data["extra"]["audit_type"] == "authentication"
    
    @patch('logging.getLogger')
    def test_log_authorization_failure(self, mock_get_logger):
        """Test logging authorization failures."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        audit_log = AuditLogger()
        audit_log.log_authorization(
            success=False,
            action="update",
            resource_type="project",
            resource_id="proj-123",
            required_role="project_manager",
            user_role="qa_engineer",
            error_code=ErrorCode.INSUFFICIENT_PERMISSIONS,
            reason="Role mismatch"
        )
        
        mock_logger.warning.assert_called_once()
        
        logged_json = mock_logger.warning.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert "Authorization for update project proj-123 - FAILED" in log_data["message"]
        assert log_data["error_code"] == "INSUFFICIENT_PERMISSIONS"
        assert log_data["extra"]["required_role"] == "project_manager"
        assert log_data["extra"]["user_role"] == "qa_engineer"
        assert log_data["extra"]["reason"] == "Role mismatch"


class TestPerformanceLogger:
    """Test PerformanceLogger functionality."""
    
    def test_performance_logger_initialization(self):
        """Test performance logger initialization."""
        perf_log = PerformanceLogger()
        assert perf_log.logger.logger.name == "qualix.performance"
    
    @patch('logging.getLogger')
    @patch('backend.app.utils.logging.time.time')
    def test_log_database_operation_success(self, mock_time, mock_get_logger):
        """Test logging successful database operations."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        # Mock time progression - need more values for all time.time() calls
        mock_time.side_effect = [1000.0, 1000.0, 1000.5, 1000.5]  # 500ms operation
        
        perf_log = PerformanceLogger()
        
        with perf_log.log_database_operation(
            operation="read",
            collection="projects",
            document_id="proj-123",
            query_params={"tenant_id": "tenant-456"}
        ):
            # Simulate database operation
            pass
        
        # Should have called debug for start and debug/info for completion
        assert mock_logger.debug.call_count >= 1
        
        # Check the completion log (last call should be completion)
        completion_calls = [call for call in mock_logger.debug.call_args_list 
                          if "complete" in json.loads(call[0][0]).get("extra", {}).get("phase", "")]
        
        if completion_calls:
            logged_json = completion_calls[-1][0][0]
            log_data = json.loads(logged_json)
            
            assert log_data["operation"] == "read"
            assert log_data["resource_type"] == "database"
            assert log_data["duration_ms"] == 500.0
            assert log_data["extra"]["collection"] == "projects"
            assert log_data["extra"]["document_id"] == "proj-123"
            assert log_data["extra"]["success"] is True
    
    @patch('logging.getLogger')
    @patch('backend.app.utils.logging.time.time')
    def test_log_database_operation_failure(self, mock_time, mock_get_logger):
        """Test logging failed database operations."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        # Mock time progression - need more values for all time.time() calls
        mock_time.side_effect = [1000.0, 1000.0, 1000.2, 1000.2]  # 200ms before failure
        
        perf_log = PerformanceLogger()
        
        test_exception = Exception("Database connection failed")
        
        with pytest.raises(Exception, match="Database connection failed"):
            with perf_log.log_database_operation(
                operation="create",
                collection="projects"
            ):
                raise test_exception
        
        # Should have called error for the failure
        mock_logger.error.assert_called()
        
        logged_json = mock_logger.error.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert log_data["operation"] == "create"
        assert log_data["error_code"] == "DATABASE_ERROR"
        assert log_data["error_severity"] == "high"
        assert log_data["extra"]["success"] is False
        assert log_data["extra"]["phase"] == "error"


class TestLogFunctionCallDecorator:
    """Test log_function_call decorator."""
    
    @patch('logging.getLogger')
    def test_sync_function_logging(self, mock_get_logger):
        """Test logging for synchronous functions."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        @log_function_call(operation="test", resource_type="test_resource")
        def test_function(arg1, arg2="default"):
            return "test_result"
        
        result = test_function("value1", arg2="value2")
        
        assert result == "test_result"
        
        # Should have called debug for start and info for completion
        assert mock_logger.debug.called
        assert mock_logger.info.called
        
        # Check completion log
        info_calls = mock_logger.info.call_args_list
        if info_calls:
            logged_json = info_calls[-1][0][0]
            log_data = json.loads(logged_json)
            
            assert "Completed test" in log_data["message"]
            assert log_data["operation"] == "test"
            assert log_data["resource_type"] == "test_resource"
            assert "duration_ms" in log_data
    
    @patch('logging.getLogger')
    def test_async_function_logging(self, mock_get_logger):
        """Test logging for asynchronous functions."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        @log_function_call(operation="async_test", resource_type="async_resource")
        async def async_test_function():
            return "async_result"
        
        # Test the async function
        import asyncio
        result = asyncio.run(async_test_function())
        
        assert result == "async_result"
        
        # Should have called debug for start and info for completion
        assert mock_logger.debug.called
        assert mock_logger.info.called
    
    @patch('logging.getLogger')
    def test_function_logging_with_exception(self, mock_get_logger):
        """Test logging when function raises exception."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        @log_function_call(operation="failing_test", resource_type="test_resource")
        def failing_function():
            raise ValueError("Test error")
        
        with pytest.raises(ValueError, match="Test error"):
            failing_function()
        
        # Should have called error for the exception
        mock_logger.error.assert_called()
        
        logged_json = mock_logger.error.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert "Failed failing_test" in log_data["message"]
        assert log_data["error_code"] == "INTERNAL_SERVER_ERROR"
        assert log_data["error_severity"] == "high"


class TestGlobalLoggerInstances:
    """Test global logger instances."""
    
    def test_audit_logger_instance(self):
        """Test global audit logger instance."""
        assert isinstance(audit_logger, AuditLogger)
        assert audit_logger.logger.logger.name == "qualix.audit"
    
    def test_performance_logger_instance(self):
        """Test global performance logger instance."""
        assert isinstance(performance_logger, PerformanceLogger)
        assert performance_logger.logger.logger.name == "qualix.performance"
    
    def test_get_structured_logger(self):
        """Test get_structured_logger function."""
        logger = get_structured_logger("test.module")
        assert isinstance(logger, StructuredLogger)
        assert logger.logger.name == "test.module"


class TestLoggingIntegration:
    """Integration tests for logging functionality."""
    
    @patch('logging.getLogger')
    def test_request_context_propagation(self, mock_get_logger):
        """Test that request context is properly propagated."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        # Set up structured logger with context
        logger = StructuredLogger("test.integration")
        logger.set_request_context(
            request_id="req-123",
            tenant_id="tenant-456",
            user_id="user-789"
        )
        
        # Log a message
        logger.info("Test message", operation="test")
        
        # Verify context was included
        logged_json = mock_logger.info.call_args[0][0]
        log_data = json.loads(logged_json)
        
        assert log_data["request_id"] == "req-123"
        assert log_data["tenant_id"] == "tenant-456"
        assert log_data["user_id"] == "user-789"
    
    def test_error_code_enum_serialization(self):
        """Test that ErrorCode enums are properly serialized."""
        logger = StructuredLogger("test.serialization")
        
        log_entry = logger._format_log_entry(
            level="ERROR",
            message="Test error",
            error_code=ErrorCode.DATABASE_ERROR,
            error_severity=ErrorSeverity.HIGH
        )
        
        # Enums should be serialized as their string values
        assert log_entry["error_code"] == "DATABASE_ERROR"
        assert log_entry["error_severity"] == "high"
    
    @patch('logging.getLogger')
    def test_logging_performance_impact(self, mock_get_logger):
        """Test that logging doesn't significantly impact performance."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        
        logger = StructuredLogger("test.performance")
        
        # Time multiple logging operations
        start_time = time.time()
        
        for i in range(100):
            logger.info(
                f"Test message {i}",
                operation="performance_test",
                resource_type="test",
                resource_id=f"test-{i}",
                extra_data={"iteration": i}
            )
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 100 log operations should complete quickly (under 1 second)
        assert duration < 1.0
        
        # Verify all logs were called
        assert mock_logger.info.call_count == 100