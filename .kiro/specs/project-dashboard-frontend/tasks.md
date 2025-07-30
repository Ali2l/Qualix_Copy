# Implementation Plan

- [x] 0. Set up local development environment for dashboard
  - Configure `/projects` route in React Router with proper authentication wrapper
  - Ensure auth context is properly injected and accessible in components
  - Add projects sidebar link in ProLayout menu configuration
  - Verify existing API client and projects service integration
  - Test basic page navigation and authentication flow
  - _Requirements: Foundation for all other requirements_

- [x] 1. Create reusable ProjectForm component for create and edit operations
  - Create ProjectForm component with Ant Design Form integration
  - Implement form validation rules for name, description, status, and priority fields
  - Add proper TypeScript interfaces for form data and validation
  - Write unit tests using Jest + React Testing Library for form validation and submission logic
  - _Requirements: 2.2, 3.3, 8.4_

- [x] 2. Enhance projects service with advanced filtering and search capabilities
  - Update getProjects method to support search, status filtering, and sorting parameters
  - Add proper TypeScript interfaces for filter parameters and responses
  - Implement error handling with retry logic for failed API requests
  - Add request debouncing for search functionality to improve performance
  - Write unit tests using Jest for service methods and error handling scenarios
  - _Requirements: 7.2, 7.3, 8.1, 8.2_

- [-] 3. Implement enhanced ProjectsListPage with full CRUD functionality
  - [x] 3.1 Update ProjectsListPage with search and filter controls
    - Add search input with debounced onChange handler for real-time filtering
    - Implement status filter dropdown with all/active/draft/archived options
    - Add proper state management for filters and integrate with API calls
    - Update table to show loading states and handle empty results
    - Write unit tests using Jest + React Testing Library for filter functionality and state management
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 8.1_

  - [ ] 3.2 Add create project functionality with drawer modal
    - Implement "Create Project" button with role-based visibility
    - Create drawer modal that opens ProjectForm component for new projects
    - Add form submission logic that calls projects service create method
    - Implement success/error handling with notifications and list refresh
    - Write integration tests using Jest + React Testing Library for create project workflow
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [ ] 3.3 Add edit project functionality with pre-populated drawer
    - Add "Edit" action buttons to table rows with role-based visibility
    - Implement edit drawer that pre-populates ProjectForm with existing data
    - Add form submission logic that calls projects service update method
    - Handle success/error scenarios with proper user feedback
    - Write integration tests using Jest + React Testing Library for edit project workflow
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [ ] 3.4 Add delete project functionality with confirmation dialog
    - Add "Delete" action buttons for tenant_admin and super_admin roles only
    - Implement confirmation dialog using existing ConfirmDialog component
    - Add delete logic that calls projects service delete method
    - Handle success/error scenarios and refresh project list
    - Write integration tests using Jest + React Testing Library for delete project workflow
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_- 

[ ] 4. Implement role-based access control and UI restrictions
  - Update ProjectsListPage to check user roles and conditionally render UI elements
  - Hide create/edit/delete buttons based on user permissions using useAuth hook
  - Implement proper access control for qa_engineer (read-only) and viewer (no access) roles
  - Add role-based messaging and tooltips to explain permission restrictions
  - Write unit tests using Jest + React Testing Library for role-based rendering logic and access control
  - ⏱️ Estimated: 1d - 🏷️ Priority: High
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5

- [ ] 5. Add comprehensive error handling and loading states
  - [ ] 5.1 Implement loading states for all async operations
    - Add skeleton loading for table while data is being fetched
    - Implement button loading spinners during form submissions
    - Add loading indicators for drawer operations and API calls
    - Create proper loading state management in component state
    - Write tests using Jest + React Testing Library to verify loading states are displayed correctly
    - _Requirements: 8.1_

  - [ ] 5.2 Add comprehensive error handling for all failure scenarios
    - Implement error handling for network failures with retry options
    - Add validation error display in forms with field-specific messages
    - Handle authentication and authorization errors with appropriate redirects
    - Add user-friendly error messages for server errors and not found cases
    - Write unit tests using Jest + React Testing Library for error handling scenarios and user feedback
    - _Requirements: 8.2, 8.3, 8.4, 8.5_

- [ ] 6. Enhance table functionality with pagination and sorting
  - Update table configuration to support server-side pagination
  - Implement column sorting with API integration for sortBy and sortOrder parameters
  - Add proper pagination controls with page size options and jump to page
  - Update URL parameters to maintain table state on page refresh
  - Write integration tests using Jest + React Testing Library for pagination and sorting functionality
  - _Requirements: 1.5, 7.4, 7.5_

- [ ] 7. Add responsive design and mobile optimization
  - Update table to be responsive with horizontal scrolling on mobile devices
  - Implement mobile-friendly drawer modals with proper sizing
  - Add responsive search and filter controls that work on small screens
  - Test and optimize touch interactions for mobile users
  - Write tests using Jest + React Testing Library to verify responsive behavior across different screen sizes
  - _Requirements: 8.1, 8.5_

- [ ] 8. Write comprehensive test suite for project dashboard functionality
  - [ ] 8.1 Create unit tests for ProjectForm component
    - Test form validation rules and error display
    - Test form submission with valid and invalid data
    - Test form reset and pre-population for edit scenarios
    - Mock API calls and test success/error handling using Jest mocks
    - _Requirements: All form-related requirements_

  - [ ] 8.2 Create unit tests for enhanced projects service
    - Test API methods with various parameter combinations
    - Test error handling and retry logic for failed requests
    - Test request debouncing and caching functionality
    - Mock API responses and test data transformation using Jest mocks
    - _Requirements: All service-related requirements_

  - [ ] 8.3 Create integration tests for ProjectsListPage
    - Test complete CRUD workflows from UI to API
    - Test role-based access control and UI rendering
    - Test search and filter functionality with real API calls
    - Test error scenarios and recovery mechanisms using Cypress for E2E testing
    - _Requirements: All page-level requirements_