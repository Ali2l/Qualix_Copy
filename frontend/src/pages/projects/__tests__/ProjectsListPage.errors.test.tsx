import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import ProjectsListPage from '../ProjectsListPage';
import { useAuth } from '../../../contexts/AuthContext';
import { projectsService } from '../../../services/projects';
import { notification } from 'antd';

// Mock dependencies
jest.mock('../../../contexts/AuthContext', () => ({
  useAuth: jest.fn()
}));
jest.mock('../../../services/projects');
jest.mock('antd', () => ({
  ...jest.requireActual('antd'),
  notification: {
    error: jest.fn(),
    warning: jest.fn(),
    success: jest.fn(),
    info: jest.fn()
  }
}));

const mockUseAuth = useAuth as jest.MockedFunction<typeof useAuth>;
const mockProjectsService = projectsService as jest.Mocked<typeof projectsService>;
const mockNotification = notification as jest.Mocked<typeof notification>;

// Mock projects data
const mockProjects = [
  {
    id: '1',
    name: 'Test Project 1',
    description: 'First test project',
    status: 'active' as const,
    priority: 'high' as const,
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
  success: true,
  message: 'Success'
};

// Test wrapper component
const TestWrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <BrowserRouter>
    {children}
  </BrowserRouter>
);

describe('ProjectsListPage - Error Handling', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    
    // Default auth mock for project_manager role
    mockUseAuth.mockReturnValue({
      currentUser: { 
        uid: 'user1', 
        email: 'test@example.com',
        role: 'project_manager'
      },
      hasAnyRole: jest.fn().mockReturnValue(true),
      loading: false,
      signOut: jest.fn()
    });

    // Default service mocks
    mockProjectsService.getProjects.mockResolvedValue(mockApiResponse);
    mockProjectsService.getProjectsDebounced.mockResolvedValue(mockApiResponse);
    mockProjectsService.cancelPendingSearches.mockImplementation(() => {});
  });

  describe('Network Error Handling', () => {
    it('should display network error banner when API call fails with network error', async () => {
      // Mock network error
      const networkError = {
        code: 'NETWORK_ERROR',
        message: 'Network Error'
      };
      mockProjectsService.getProjects.mockRejectedValue(networkError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for error to be displayed
      await waitFor(() => {
        expect(screen.getByText('Connection Issues')).toBeInTheDocument();
        expect(screen.getByText('Having trouble connecting to the server. Some features may not work properly.')).toBeInTheDocument();
      });

      // Should show retry button
      expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument();
    });

    it('should retry API call when retry button is clicked', async () => {
      const user = userEvent.setup();
      
      // Mock initial network error, then success
      mockProjectsService.getProjects
        .mockRejectedValueOnce({ code: 'NETWORK_ERROR', message: 'Network Error' })
        .mockResolvedValueOnce(mockApiResponse);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for error banner
      await waitFor(() => {
        expect(screen.getByText('Connection Issues')).toBeInTheDocument();
      });

      // Click retry button
      const retryButton = screen.getByRole('button', { name: /retry/i });
      await act(async () => {
        await user.click(retryButton);
      });

      // Should call API again and show success
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledTimes(2);
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });
    });
  });

  describe('Authentication Error Handling', () => {
    it('should handle 401 unauthorized errors', async () => {
      const authError = {
        response: { status: 401 },
        code: 'UNAUTHORIZED',
        message: 'Unauthorized'
      };
      mockProjectsService.getProjects.mockRejectedValue(authError);

      // Mock window.location.href
      delete (window as any).location;
      window.location = { href: '' } as any;

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Should show notification about session expiry
      await waitFor(() => {
        expect(mockNotification.warning).toHaveBeenCalledWith(
          expect.objectContaining({
            description: 'Your session has expired. Please log in again.'
          })
        );
      });
    });

    it('should handle 403 forbidden errors', async () => {
      const forbiddenError = {
        response: { status: 403 },
        code: 'FORBIDDEN',
        message: 'Forbidden'
      };
      mockProjectsService.getProjects.mockRejectedValue(forbiddenError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Should show notification about permissions
      await waitFor(() => {
        expect(mockNotification.warning).toHaveBeenCalledWith(
          expect.objectContaining({
            description: expect.stringContaining('permission')
          })
        );
      });
    });
  });

  describe('Server Error Handling', () => {
    it('should handle 500 server errors with retry option', async () => {
      const serverError = {
        response: { status: 500 },
        code: 'SERVER_ERROR',
        message: 'Internal Server Error'
      };
      mockProjectsService.getProjects.mockRejectedValue(serverError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Should show error notification with retry button
      await waitFor(() => {
        expect(mockNotification.error).toHaveBeenCalledWith(
          expect.objectContaining({
            description: 'Server error occurred. Please try again later.',
            btn: expect.anything()
          })
        );
      });
    });

    it('should handle 404 not found errors', async () => {
      const notFoundError = {
        response: { status: 404 },
        code: 'NOT_FOUND',
        message: 'Not Found'
      };
      mockProjectsService.getProjects.mockRejectedValue(notFoundError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Should show info notification
      await waitFor(() => {
        expect(mockNotification.info).toHaveBeenCalledWith(
          expect.objectContaining({
            description: 'The requested resource was not found. It may have been deleted.'
          })
        );
      });
    });
  });

  describe('Form Error Handling', () => {
    it('should handle validation errors in create form', async () => {
      const user = userEvent.setup();
      
      // Mock validation error
      const validationError = {
        response: { 
          status: 422,
          data: {
            message: 'Validation failed',
            details: {
              name: ['Name is required']
            }
          }
        }
      };
      mockProjectsService.createProject.mockRejectedValue(validationError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Open create drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Wait for form to load
      await waitFor(() => {
        expect(screen.getByText('Create New Project')).toBeInTheDocument();
      });

      // Submit form without filling required fields
      const submitButton = screen.getByText('Create Project');
      await act(async () => {
        await user.click(submitButton);
      });

      // Should show validation error notification
      await waitFor(() => {
        expect(mockNotification.warning).toHaveBeenCalledWith(
          expect.objectContaining({
            message: 'Validation Error'
          })
        );
      });
    });

    it('should handle form errors in edit form', async () => {
      const user = userEvent.setup();
      
      // Mock update error
      const updateError = {
        response: { status: 500 },
        message: 'Update failed'
      };
      mockProjectsService.updateProject.mockRejectedValue(updateError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Click edit button
      const editButtons = screen.getAllByText('Edit');
      await act(async () => {
        await user.click(editButtons[0]);
      });

      // Wait for edit form to load
      await waitFor(() => {
        expect(screen.getByText('Edit Project')).toBeInTheDocument();
      });

      // Submit form
      const submitButton = screen.getByText('Save Changes');
      await act(async () => {
        await user.click(submitButton);
      });

      // Should show error notification
      await waitFor(() => {
        expect(mockNotification.error).toHaveBeenCalledWith(
          expect.objectContaining({
            message: 'Update Failed'
          })
        );
      });

      // Form should remain open
      expect(screen.getByText('Edit Project')).toBeInTheDocument();
    });
  });

  describe('Delete Error Handling', () => {
    it('should handle delete errors gracefully', async () => {
      const user = userEvent.setup();
      
      // Mock tenant_admin role for delete permissions
      mockUseAuth.mockReturnValue({
        currentUser: { 
          uid: 'user1', 
          email: 'test@example.com',
          role: 'tenant_admin'
        },
        hasAnyRole: jest.fn().mockReturnValue(true),
        loading: false,
        signOut: jest.fn()
      });

      // Mock delete error
      const deleteError = {
        response: { status: 403 },
        message: 'Permission denied'
      };
      mockProjectsService.deleteProject.mockRejectedValue(deleteError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Click delete button
      const deleteButtons = screen.getAllByText('Delete');
      await act(async () => {
        await user.click(deleteButtons[0]);
      });

      // Confirm deletion
      await waitFor(() => {
        expect(screen.getByText('Delete Project')).toBeInTheDocument();
      });

      const confirmButton = screen.getByRole('button', { name: /delete/i });
      await act(async () => {
        await user.click(confirmButton);
      });

      // Should show permission error
      await waitFor(() => {
        expect(mockNotification.warning).toHaveBeenCalledWith(
          expect.objectContaining({
            message: 'Permission Denied',
            description: expect.stringContaining('permission')
          })
        );
      });
    });

    it('should handle delete of already deleted project', async () => {
      const user = userEvent.setup();
      
      // Mock tenant_admin role for delete permissions
      mockUseAuth.mockReturnValue({
        currentUser: { 
          uid: 'user1', 
          email: 'test@example.com',
          role: 'tenant_admin'
        },
        hasAnyRole: jest.fn().mockReturnValue(true),
        loading: false,
        signOut: jest.fn()
      });

      // Mock 404 error (project already deleted)
      const notFoundError = {
        response: { status: 404 },
        message: 'Project not found'
      };
      mockProjectsService.deleteProject.mockRejectedValue(notFoundError);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Click delete button
      const deleteButtons = screen.getAllByText('Delete');
      await act(async () => {
        await user.click(deleteButtons[0]);
      });

      // Confirm deletion
      await waitFor(() => {
        expect(screen.getByText('Delete Project')).toBeInTheDocument();
      });

      const confirmButton = screen.getByRole('button', { name: /delete/i });
      await act(async () => {
        await user.click(confirmButton);
      });

      // Should show info about already deleted project
      await waitFor(() => {
        expect(mockNotification.info).toHaveBeenCalledWith(
          expect.objectContaining({
            message: 'Project Already Deleted',
            description: expect.stringContaining('already been deleted')
          })
        );
      });

      // Should refresh the list
      expect(mockProjectsService.getProjects).toHaveBeenCalledTimes(2);
    });
  });

  describe('Error Recovery', () => {
    it('should clear errors when operations succeed after failure', async () => {
      const user = userEvent.setup();
      
      // Mock initial error, then success
      mockProjectsService.getProjects
        .mockRejectedValueOnce({ code: 'NETWORK_ERROR', message: 'Network Error' })
        .mockResolvedValueOnce(mockApiResponse);

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for error banner
      await waitFor(() => {
        expect(screen.getByText('Connection Issues')).toBeInTheDocument();
      });

      // Click retry
      const retryButton = screen.getByRole('button', { name: /retry/i });
      await act(async () => {
        await user.click(retryButton);
      });

      // Error banner should disappear
      await waitFor(() => {
        expect(screen.queryByText('Connection Issues')).not.toBeInTheDocument();
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });
    });

    it('should reset form errors when drawer is closed and reopened', async () => {
      const user = userEvent.setup();
      
      // Mock form error
      mockProjectsService.createProject.mockRejectedValue({
        response: { status: 422 },
        message: 'Validation failed'
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Open create drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      // Submit form to trigger error
      await waitFor(() => {
        expect(screen.getByText('Create New Project')).toBeInTheDocument();
      });

      const submitButton = screen.getByText('Create Project');
      await act(async () => {
        await user.click(submitButton);
      });

      // Wait for error to appear
      await waitFor(() => {
        expect(screen.getByText('Form Error')).toBeInTheDocument();
      });

      // Close drawer
      const cancelButton = screen.getByText('Cancel');
      await act(async () => {
        await user.click(cancelButton);
      });

      // Reopen drawer
      await act(async () => {
        await user.click(createButton);
      });

      // Error should be cleared
      await waitFor(() => {
        expect(screen.queryByText('Form Error')).not.toBeInTheDocument();
      });
    });
  });
});