import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import ProjectsListPage from '../ProjectsListPage';
import { useAuth } from '../../../contexts/AuthContext';
import { projectsService } from '../../../services/projects';
import { message } from 'antd';

// Mock dependencies
jest.mock('../../../contexts/AuthContext', () => ({
  useAuth: jest.fn()
}));
jest.mock('../../../services/projects');
jest.mock('antd', () => ({
  ...jest.requireActual('antd'),
  message: {
    error: jest.fn(),
    success: jest.fn()
  }
}));

const mockUseAuth = useAuth as jest.MockedFunction<typeof useAuth>;
const mockProjectsService = projectsService as jest.Mocked<typeof projectsService>;
const mockMessage = message as jest.Mocked<typeof message>;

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
  },
  {
    id: '2',
    name: 'Test Project 2',
    description: 'Second test project',
    status: 'draft' as const,
    priority: 'medium' as const,
    tenant_id: 'tenant1',
    created_by: 'user1',
    created_at: '2024-01-02T00:00:00Z',
    updated_at: '2024-01-02T00:00:00Z',
    total_stories: 3,
    total_test_cases: 6,
    team_size: 2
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

describe('ProjectsListPage - Loading States', () => {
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
    mockProjectsService.createProject.mockResolvedValue({
      data: mockProjects[0],
      success: true,
      message: 'Success'
    });
    mockProjectsService.updateProject.mockResolvedValue({
      data: mockProjects[0],
      success: true,
      message: 'Success'
    });
    mockProjectsService.deleteProject.mockResolvedValue({
      data: undefined,
      success: true,
      message: 'Success'
    });
    mockProjectsService.cancelPendingSearches.mockImplementation(() => {});
  });

  describe('Initial Loading States', () => {
    it('should show skeleton loading on initial page load', async () => {
      // Mock delayed response for initial load
      mockProjectsService.getProjects.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve(mockApiResponse), 200))
      );

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Should show skeleton loading initially
      expect(screen.getAllByTestId('skeleton')).toHaveLength(2);

      // Wait for data to load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      }, { timeout: 3000 });

      // Skeleton should be gone
      expect(screen.queryByTestId('skeleton')).not.toBeInTheDocument();
    });

    it('should show table loading spinner for subsequent data fetches', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Mock delayed response for filter change
      mockProjectsService.getProjects.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve(mockApiResponse), 200))
      );

      // Change status filter to trigger new API call
      const statusSelect = screen.getByDisplayValue('All Status');
      await act(async () => {
        await userEvent.click(statusSelect);
      });

      const activeOption = screen.getByText('Active');
      await act(async () => {
        await userEvent.click(activeOption);
      });

      // Should show table loading spinner (not skeleton)
      await waitFor(() => {
        expect(screen.getByTestId('spin')).toBeInTheDocument();
      });

      // Wait for loading to complete
      await waitFor(() => {
        expect(screen.queryByTestId('spin')).not.toBeInTheDocument();
      }, { timeout: 3000 });
    });
  });

  describe('Form Loading States', () => {
    it('should show loading spinner on create form submission', async () => {
      const user = userEvent.setup();

      // Mock delayed create response
      mockProjectsService.createProject.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({
          data: mockProjects[0],
          success: true,
          message: 'Success'
        }), 200))
      );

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

      // Wait for drawer to open and form to load
      await waitFor(() => {
        expect(screen.getByText('Create New Project')).toBeInTheDocument();
      });

      // Fill form
      const nameInput = screen.getByPlaceholderText('Enter project name');
      await act(async () => {
        await user.type(nameInput, 'New Test Project');
      });

      // Submit form
      const submitButton = screen.getByText('Create Project');
      await act(async () => {
        await user.click(submitButton);
      });

      // Should show loading spinner on submit button
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Create Project/i })).toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
      });

      // Wait for form submission to complete
      await waitFor(() => {
        expect(mockMessage.success).toHaveBeenCalledWith('Project created successfully');
      }, { timeout: 3000 });
    });

    it('should show loading spinner on edit form submission', async () => {
      const user = userEvent.setup();

      // Mock delayed update response
      mockProjectsService.updateProject.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({
          data: mockProjects[0],
          success: true,
          message: 'Success'
        }), 200))
      );

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Click edit button for first project
      const editButtons = screen.getAllByText('Edit');
      await act(async () => {
        await user.click(editButtons[0]);
      });

      // Wait for edit drawer to open
      await waitFor(() => {
        expect(screen.getByText('Edit Project')).toBeInTheDocument();
      });

      // Submit form
      const submitButton = screen.getByText('Save Changes');
      await act(async () => {
        await user.click(submitButton);
      });

      // Should show loading spinner on submit button
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Save Changes/i })).toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
      });

      // Wait for form submission to complete
      await waitFor(() => {
        expect(mockMessage.success).toHaveBeenCalledWith('Project updated successfully');
      }, { timeout: 3000 });
    });
  });

  describe('Drawer Loading States', () => {
    it('should show loading indicator when opening create drawer', async () => {
      const user = userEvent.setup();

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

      // Should briefly show loading indicator
      await waitFor(() => {
        expect(screen.getByText('Loading form...')).toBeInTheDocument();
      });

      // Loading should disappear and form should appear
      await waitFor(() => {
        expect(screen.queryByText('Loading form...')).not.toBeInTheDocument();
        expect(screen.getByPlaceholderText('Enter project name')).toBeInTheDocument();
      });
    });

    it('should show loading indicator when opening edit drawer', async () => {
      const user = userEvent.setup();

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

      // Should briefly show loading indicator
      await waitFor(() => {
        expect(screen.getByText('Loading project data...')).toBeInTheDocument();
      });

      // Loading should disappear and form should appear
      await waitFor(() => {
        expect(screen.queryByText('Loading project data...')).not.toBeInTheDocument();
        expect(screen.getByDisplayValue('Test Project 1')).toBeInTheDocument();
      });
    });
  });

  describe('Delete Button Loading States', () => {
    it('should show loading spinner on delete button during deletion', async () => {
      const user = userEvent.setup();

      // Mock delayed delete response
      mockProjectsService.deleteProject.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve({
          data: undefined,
          success: true,
          message: 'Success'
        }), 200))
      );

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

      // Confirm deletion in dialog
      await waitFor(() => {
        expect(screen.getByText('Delete Project')).toBeInTheDocument();
      });

      const confirmButton = screen.getByRole('button', { name: /delete/i });
      await act(async () => {
        await user.click(confirmButton);
      });

      // Should show loading spinner on delete button
      await waitFor(() => {
        const deleteButton = screen.getAllByText('Delete')[0];
        expect(deleteButton.closest('button')).toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
      });

      // Wait for deletion to complete
      await waitFor(() => {
        expect(mockMessage.success).toHaveBeenCalledWith('Project "Test Project 1" has been deleted successfully');
      }, { timeout: 3000 });
    });

    it('should handle multiple simultaneous delete operations', async () => {
      const user = userEvent.setup();

      // Mock delayed delete responses
      mockProjectsService.deleteProject.mockImplementation(
        (id) => new Promise(resolve => setTimeout(() => resolve({
          data: undefined,
          success: true,
          message: 'Success'
        }), 200))
      );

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

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
        expect(screen.getByText('Test Project 2')).toBeInTheDocument();
      });

      // Start first delete operation
      const deleteButtons = screen.getAllByText('Delete');
      await act(async () => {
        await user.click(deleteButtons[0]);
      });

      await waitFor(() => {
        expect(screen.getByText('Delete Project')).toBeInTheDocument();
      });

      const confirmButton = screen.getByRole('button', { name: /delete/i });
      await act(async () => {
        await user.click(confirmButton);
      });

      // First delete button should show loading
      await waitFor(() => {
        const firstDeleteButton = screen.getAllByText('Delete')[0];
        expect(firstDeleteButton.closest('button')).toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
      });

      // Second delete button should not show loading
      const secondDeleteButton = screen.getAllByText('Delete')[1];
      expect(secondDeleteButton.closest('button')).not.toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
    });
  });

  describe('Loading State Management', () => {
    it('should properly reset loading states after successful operations', async () => {
      const user = userEvent.setup();

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Wait for initial load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Open and close create drawer
      const createButton = screen.getByText('New Project');
      await act(async () => {
        await user.click(createButton);
      });

      await waitFor(() => {
        expect(screen.getByText('Create New Project')).toBeInTheDocument();
      });

      // Close drawer
      const cancelButton = screen.getByText('Cancel');
      await act(async () => {
        await user.click(cancelButton);
      });

      // Drawer should be closed and no loading states should remain
      await waitFor(() => {
        expect(screen.queryByText('Create New Project')).not.toBeInTheDocument();
        expect(screen.queryByText('Loading form...')).not.toBeInTheDocument();
      });
    });

    it('should handle loading state cleanup on component unmount', () => {
      const { unmount } = render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Unmount component
      unmount();

      // Should cancel pending searches
      expect(mockProjectsService.cancelPendingSearches).toHaveBeenCalled();
    });
  });

  describe('Error Handling with Loading States', () => {
    it('should reset loading states when API calls fail', async () => {
      const user = userEvent.setup();

      // Mock failed create request
      mockProjectsService.createProject.mockRejectedValue(new Error('API Error'));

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

      await waitFor(() => {
        expect(screen.getByText('Create New Project')).toBeInTheDocument();
      });

      // Fill and submit form
      const nameInput = screen.getByPlaceholderText('Enter project name');
      await act(async () => {
        await user.type(nameInput, 'New Test Project');
      });

      const submitButton = screen.getByText('Create Project');
      await act(async () => {
        await user.click(submitButton);
      });

      // Should show loading initially
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Create Project/i })).toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
      });

      // Loading should be reset after error
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /Create Project/i })).not.toHaveAttribute('class', expect.stringContaining('ant-btn-loading'));
      }, { timeout: 3000 });

      // Error message should be shown
      expect(mockMessage.error).toHaveBeenCalledWith('Failed to create project. Please try again.');
    });
  });
});