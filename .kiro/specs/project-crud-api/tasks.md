# Implementation Plan

- [x] 1. Update Pydantic models for complete project CRUD operations
  - Enhance existing ProjectBase, ProjectCreate, ProjectUpdate, and ProjectResponse models
  - Add validation rules for name trimming and length constraints
  - Add ProjectArchiveResponse model for delete operations
  - Add proper field descriptions and validation messages
  - _Requirements: 1.1, 2.2, 3.2, 6.1_

- [x] 2. Implement core project service methods with Firestore integration
  - [x] 2.1 Implement create_project method with metadata and tenant isolation
    - Write create_project method that adds tenant_id, created_by, and timestamps
    - Implement proper Firestore document creation with auto-generated IDs
    - Add input validation and error handling for creation failures
    - Write unit tests for project creation with various input scenarios
    - _Requirements: 1.1, 1.2, 1.3, 5.1, 5.5_

  - [x] 2.2 Implement get_project method with tenant validation
    - Write get_project method that retrieves project by ID
    - Implement tenant isolation check to prevent cross-tenant access
    - Add proper error handling for non-existent projects
    - Write unit tests for project retrieval and tenant isolation
    - _Requirements: 2.3, 2.4, 5.2, 5.4_

  - [x] 2.3 Implement list_projects method with filtering and pagination
    - Write list_projects method with tenant filtering
    - Implement ordering by created_at in descending order
    - Add support for status filtering and search functionality
    - Add pagination support with limit and offset
    - Write unit tests for project listing with various filters
    - _Requirements: 2.1, 2.2, 2.5, 5.2_

  - [x] 2.4 Implement update_project method with ownership validation
    - Write update_project method that validates project ownership
    - Implement field-level updates for name, description, and status only
    - Add updated_at timestamp and updated_by user tracking
    - Add proper error handling for non-existent or cross-tenant projects
    - Write unit tests for project updates and validation scenarios
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 5.3_

  - [x] 2.5 Implement archive_project method for soft deletion
    - Write archive_project method that sets status to "archived"
    - Add archived_at timestamp and archived_by user tracking
    - Implement tenant ownership validation before archiving
    - Add proper error handling for non-existent projects
    - Write unit tests for project archiving and validation
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 5.3_

- [x] 3. Update project routes to use real service methods
  - [x] 3.1 Implement GET /projects endpoint with service integration
    - Replace placeholder implementation with actual project service calls
    - Add proper request context extraction for user and tenant information
    - Implement query parameter handling for pagination and filtering
    - Add comprehensive error handling with proper HTTP status codes
    - Write integration tests for the list projects endpoint
    - _Requirements: 2.1, 2.2, 2.4, 2.5, 6.1, 6.4_

  - [x] 3.2 Implement POST /projects endpoint with validation
    - Replace placeholder implementation with actual project creation
    - Add request body validation using Pydantic models
    - Extract user and tenant context from middleware
    - Implement proper error responses for validation failures
    - Write integration tests for project creation scenarios
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 6.1, 6.6_

  - [x] 3.3 Implement GET /projects/{id} endpoint with tenant isolation
    - Replace placeholder implementation with actual project retrieval
    - Add tenant isolation validation using middleware context
    - Implement proper 404 responses for non-existent or cross-tenant projects
    - Add comprehensive error handling for various failure scenarios
    - Write integration tests for project retrieval and security
    - _Requirements: 2.3, 2.4, 5.2, 5.4, 6.4_

  - [x] 3.4 Implement PUT /projects/{id} endpoint with authorization
    - Replace placeholder implementation with actual project updates
    - Add role-based authorization checks for update permissions
    - Implement partial update logic using Pydantic models
    - Add proper validation and error handling for update operations
    - Write integration tests for project updates and authorization
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 6.1, 6.3, 6.6_

  - [x] 3.5 Implement DELETE /projects/{id} endpoint with soft deletion
    - Replace placeholder implementation with actual project archiving
    - Add role-based authorization checks for delete permissions
    - Implement soft deletion by updating project status
    - Add proper error handling and 204 response for successful archiving
    - Write integration tests for project archiving and authorization
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 6.1, 6.3, 6.4_

- [x] 4. Add role-based authorization decorators and middleware integration
  - Create role validation functions for project operations
  - Implement authorization decorators for different permission levels
  - Add proper integration with existing auth and tenant middleware
  - Write unit tests for authorization logic and role validation
  - _Requirements: 3.6, 4.6, 6.3_

- [x] 5. Implement comprehensive error handling and logging
  - [x] 5.1 Create standardized error response models
    - Define error response Pydantic models with consistent structure
    - Implement error code constants for different error types
    - Add proper error message formatting and localization support
    - Write unit tests for error response formatting
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_

  - [x] 5.2 Add comprehensive logging for audit and debugging
    - Implement structured logging for all project operations
    - Add audit logging for create, update, and delete operations
    - Include user context and tenant information in log entries
    - Add performance logging for database operations
    - Write tests to verify logging functionality
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 6. Write comprehensive test suite for project CRUD operations
  - [x] 6.1 Create unit tests for project service methods
    - Write tests for each service method with mocked Firestore client
    - Test error conditions, edge cases, and validation scenarios
    - Verify tenant isolation logic and security boundaries
    - Test data transformation and metadata handling
    - _Requirements: All requirements for comprehensive coverage_

  - [x] 6.2 Create integration tests for API endpoints
    - Write end-to-end tests for all CRUD operations
    - Test authentication and authorization flows
    - Verify proper HTTP status codes and response formats
    - Test error scenarios and edge cases
    - _Requirements: All requirements for comprehensive coverage_

  - [x] 6.3 Create test fixtures and utilities
    - Create reusable test data fixtures for projects
    - Implement test database setup and cleanup utilities
    - Add helper functions for authentication and tenant context
    - Create mock data generators for various test scenarios
    - _Requirements: Supporting infrastructure for all requirements_