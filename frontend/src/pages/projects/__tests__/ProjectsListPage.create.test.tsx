import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';

// Mock the projects service
jest.mock('../../../services/projects', () => ({
  projectsService: {
    createProject: jest.fn(),
    getProjects: jest.fn(),
    getProjectsDebounced: jest.fn(),
    cancelPendingSearches: jest.fn()
  }
}));

// Mock the auth context
jest.mock('../../../contexts/AuthContext', () => ({
  useAuth: jest.fn()
}));

// Import after mocking
import { useAuth } from '../../../contexts/AuthContext';
const mockUseAuth = useAuth as jest.MockedFunction<typeof useAuth>;

// Mock antd message
jest.mock('antd', () => ({
  ...jest.requireActual('antd'),
  message: {
    success: jest.fn(),
    error: jest.fn()
  }
}));

// Mock ProjectForm component to avoid complex form testing
jest.mock('../../../components/projects/ProjectForm', () => ({
  __esModule: true,
  default: jest.fn(({ onSubmit, onCancel, loading }) => (
    <div data-testid="project-form">
      <button
        data-testid="form-submit"
        onClick={() => onSubmit({ name: 'Test Project', status: 'active', priority: 'medium' })}
        disabled={loading}
      >
        {loading ? 'Creating...' : 'Create Project'}
      </button>
      <button data-testid="form-cancel" onClick={onCancel}>
        Cancel
      </button>
    </div>
  ))
}));

// Import the component after mocking
import ProjectsListPage from '../ProjectsListPage';
import { message } from 'antd';
import { projectsService } from '../../../services/projects';
import MockProjectForm from '../../../components/projects/ProjectForm';

// Mock projects data
const mockProjects = [
  {
    id: '1',
    name: 'Existing Project',
    description: 'An existing project',
    status: 'active' as const,
    priority: 'medium' as const,
    tenant_id: 'tenant1',
    created_by: 'user1',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
    total_stories: 5,
    total_test_cases: 10,
    team_size: 3
  }
];

const mockApiResponse = {
  data: {
    projects: mockProjects,
    total: mockProjects.length,
    page: 1,
    limit: 10
  },
  status: 'success' as const,
  message: 'Success'
};

// Test wrapper component
const TestWrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <BrowserRouter>
    {children}
  </BrowserRouter>
);

describe('ProjectsListPage - Create Project Functionality', () => {
  const mockCreateProject = projectsService.createProject as jest.MockedFunction<typeof projectsService.createProject>;
  const mockGetProjects = projectsService.getProjects as jest.MockedFunction<typeof projectsService.getProjects>;
  const mockProjectsService = projectsService as jest.Mocked<typeof projectsService>;

  beforeEach(() => {
    jest.clearAllMocks();

    // Default auth mock
    mockUseAuth.mockReturnValue({
      currentUser: {
        uid: 'user1',
        email: 'test@example.com',
        displayName: 'Test User',
        photoURL: null,
        emailVerified: true,
        getIdToken: jest.fn(),
        getIdTokenResult: jest.fn()
      },
      hasAnyRole: jest.fn().mockReturnValue(true),
      hasRole: jest.fn(),
      loading: false,
      login: jest.fn(),
      register: jest.fn(),
      logout: jest.fn()
    });

    // Default service mock
    mockGetProjects.mockResolvedValue(mockApiResponse);
    mockProjectsService.getProjectsDebounced.mockResolvedValue(mockApiResponse);
    mockProjectsService.cancelPendingSearches.mockImplementation(() => { });
    mockCreateProject.mockResolvedValue({
      data: {
        id: '2',
        name: 'Test Project',
        description: 'Test project description',
        status: 'active',
        priority: 'medium',
        tenant_id: 'tenant1',
        created_by: 'user1',
        created_at: '2024-01-02T00:00:00Z',
        updated_at: '2024-01-02T00:00:00Z'
      },
      status: 'success' as const,
      message: 'Project created successfully'
    });
  });

  describe('Create Button Visibility', () => {
    it('should show create button for authorized roles', async () => {
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: jest.fn().mockReturnValue(true),
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByText('New Project')).toBeInTheDocument();
      });
    });

    it('should hide create button for unauthorized roles', async () => {
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: jest.fn().mockReturnValue(false),
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.queryByText('New Project')).not.toBeInTheDocument();
      });
    });

    it('should call hasAnyRole with correct role parameters', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        const mockAuth = mockUseAuth.mock.results[0].value;
        expect(mockAuth.hasAnyRole).toHaveBeenCalledWith(['project_manager', 'tenant_admin', 'super_admin']);
      });
    });
  });

  describe('Create Drawer Functionality', () => {
    it('should open create drawer when create button is clicked', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByText('New Project')).toBeInTheDocument();
      });

      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      expect(screen.getByText('Create New Project')).toBeInTheDocument();
      expect(screen.getByTestId('project-form')).toBeInTheDocument();
    });

    it('should close create drawer when cancel is clicked', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      expect(screen.getByText('Create New Project')).toBeInTheDocument();

      // Close drawer
      const cancelButton = screen.getByTestId('form-cancel');
      await act(async () => {
        await user.click(cancelButton);
      });

      await waitFor(() => {
        expect(screen.queryByText('Create New Project')).not.toBeInTheDocument();
      });
    });

    it('should close drawer when clicking outside (onClose)', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      expect(screen.getByText('Create New Project')).toBeInTheDocument();

      // Find and click the close button (X) in the drawer header
      const closeButton = screen.getByRole('button', { name: /close/i });
      await act(async () => {
        await user.click(closeButton);
      });

      await waitFor(() => {
        expect(screen.queryByText('Create New Project')).not.toBeInTheDocument();
      });
    });
  });

  describe('Project Creation Process', () => {
    it('should create project successfully and refresh list', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Submit form
      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify API calls
      await waitFor(() => {
        expect(mockCreateProject).toHaveBeenCalledWith({
          name: 'Test Project',
          status: 'active',
          priority: 'medium'
        });
      });

      // Verify success message
      expect(message.success).toHaveBeenCalledWith('Project created successfully');

      // Verify drawer is closed
      await waitFor(() => {
        expect(screen.queryByText('Create New Project')).not.toBeInTheDocument();
      });

      // Verify projects list is refreshed
      expect(mockGetProjects).toHaveBeenCalledTimes(2); // Initial load + refresh after create
    });

    it('should handle project creation failure', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });
      mockCreateProject.mockRejectedValue(new Error('Creation failed'));

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Submit form
      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify error handling
      await waitFor(() => {
        expect(message.error).toHaveBeenCalledWith('Creation failed');
      });

      // Verify drawer remains open on error
      expect(screen.getByText('Create New Project')).toBeInTheDocument();
    });

    it('should handle API response with no data', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });
      mockCreateProject.mockResolvedValue({
        data: null as any,
        status: 'error' as const,
        message: 'Validation error'
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Submit form
      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify error handling
      await waitFor(() => {
        expect(message.error).toHaveBeenCalledWith('Validation error');
      });

      // Verify drawer remains open on error
      expect(screen.getByText('Create New Project')).toBeInTheDocument();
    });

    it('should show loading state during project creation', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      // Mock a delayed response
      mockCreateProject.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({
          data: {
            id: '2',
            name: 'Test Project',
            description: 'Test project description',
            status: 'active',
            priority: 'medium',
            tenant_id: 'tenant1',
            created_by: 'user1',
            created_at: '2024-01-02T00:00:00Z',
            updated_at: '2024-01-02T00:00:00Z'
          },
          status: 'success' as const,
          message: 'Success'
        }), 100))
      );

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Submit form
      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify loading state
      expect(screen.getByText('Creating...')).toBeInTheDocument();
      expect(submitButton).toBeDisabled();

      // Wait for completion
      await waitFor(() => {
        expect(message.success).toHaveBeenCalled();
      });
    });
  });

  describe('Form Integration', () => {
    it('should pass correct props to ProjectForm', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Verify ProjectForm was called with correct props
      expect(MockProjectForm).toHaveBeenCalledWith(
        expect.objectContaining({
          mode: 'create',
          onSubmit: expect.any(Function),
          onCancel: expect.any(Function),
          loading: false
        }),
        expect.any(Object)
      );
    });

    it('should pass loading state to ProjectForm', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      // Mock delayed response to capture loading state
      mockCreateProject.mockImplementation(
        () => new Promise(resolve => setTimeout(resolve, 100))
      );

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Submit form to trigger loading
      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify loading prop is passed
      expect(MockProjectForm).toHaveBeenCalledWith(
        expect.objectContaining({
          loading: true
        }),
        expect.any(Object)
      );
    });
  });

  describe('Drawer Configuration', () => {
    it('should configure drawer with correct properties', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Verify drawer title
      expect(screen.getByText('Create New Project')).toBeInTheDocument();

      // Verify drawer is open
      const drawer = screen.getByRole('dialog');
      expect(drawer).toBeInTheDocument();
    });

    it('should destroy drawer content on close', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Open and close drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      const closeButton = screen.getByRole('button', { name: /close/i });
      await act(async () => {
        await user.click(closeButton);
      });

      // Verify form is destroyed
      await waitFor(() => {
        expect(screen.queryByTestId('project-form')).not.toBeInTheDocument();
      });
    });
  });

  describe('List Refresh After Creation', () => {
    it('should refresh projects list with current filters after successful creation', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(mockGetProjects).toHaveBeenCalledTimes(1);
      });

      // Set some filters first
      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      await act(async () => {
        await user.type(searchInput, 'test');
      });

      // Open drawer and create project
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify refresh call includes current filters
      await waitFor(() => {
        expect(mockGetProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          search: 'test',
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });

    it('should reset to first page when refreshing after creation', async () => {
      const user = userEvent.setup();
      const mockHasAnyRole = jest.fn().mockReturnValue(true);
      mockUseAuth.mockReturnValue({
        currentUser: {
          uid: 'user1',
          email: 'test@example.com',
          displayName: 'Test User',
          photoURL: null,
          emailVerified: true,
          getIdToken: jest.fn(),
          getIdTokenResult: jest.fn()
        },
        hasAnyRole: mockHasAnyRole,
        hasRole: jest.fn(),
        loading: false,
        login: jest.fn(),
        register: jest.fn(),
        logout: jest.fn()
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Create project
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      const submitButton = screen.getByTestId('form-submit');
      await act(async () => {
        await user.click(submitButton);
      });

      // Verify refresh call uses page 1
      await waitFor(() => {
        const lastCall = mockGetProjects.mock.calls[mockGetProjects.mock.calls.length - 1];
        expect(lastCall[0]).toEqual(expect.objectContaining({
          page: 1
        }));
      });
    });
  });
});