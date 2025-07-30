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
  },
  {
    id: '3',
    name: 'Archived Project',
    description: 'Archived test project',
    status: 'archived' as const,
    priority: 'low' as const,
    tenant_id: 'tenant1',
    created_by: 'user1',
    created_at: '2024-01-03T00:00:00Z',
    updated_at: '2024-01-03T00:00:00Z',
    total_stories: 1,
    total_test_cases: 2,
    team_size: 1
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

describe('ProjectsListPage - Search and Filter Controls', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    
    // Default auth mock
    mockUseAuth.mockReturnValue({
      currentUser: { uid: 'user1', email: 'test@example.com' },
      hasAnyRole: jest.fn().mockReturnValue(true),
      loading: false,
      signOut: jest.fn()
    });

    // Default service mock
    mockProjectsService.getProjects.mockResolvedValue(mockApiResponse);
    mockProjectsService.getProjectsDebounced.mockResolvedValue(mockApiResponse);
    mockProjectsService.cancelPendingSearches.mockImplementation(() => {});
  });

  describe('Initial Load and Display', () => {
    it('should render projects table with search and filter controls', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Check for search input
      expect(screen.getByPlaceholderText('Search projects by name or description...')).toBeInTheDocument();
      
      // Check for status filter
      expect(screen.getByDisplayValue('All Status')).toBeInTheDocument();
      
      // Check for clear filters button
      expect(screen.getByText('Clear Filters')).toBeInTheDocument();

      // Wait for projects to load
      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
        expect(screen.getByText('Test Project 2')).toBeInTheDocument();
      });

      // Check projects count display
      expect(screen.getByText('3 projects found')).toBeInTheDocument();
    });

    it('should call getProjects with default parameters on mount', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });

    it('should show loading state initially', () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });
  });

  describe('Search Functionality', () => {
    it('should call debounced search when typing in search input', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      
      await act(async () => {
        await user.type(searchInput, 'Test Project');
      });

      await waitFor(() => {
        expect(mockProjectsService.getProjectsDebounced).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          search: 'Test Project',
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });

    it('should use regular getProjects when search is empty', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      
      // Type and then clear
      await act(async () => {
        await user.type(searchInput, 'test');
        await user.clear(searchInput);
      });

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });

    it('should reset to first page when searching', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      
      await act(async () => {
        await user.type(searchInput, 'Project 1');
      });

      await waitFor(() => {
        expect(mockProjectsService.getProjectsDebounced).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          search: 'Project 1',
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });
  });

  describe('Status Filter Functionality', () => {
    it('should filter by status when status dropdown changes', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Click on status dropdown
      const statusSelect = screen.getByDisplayValue('All Status');
      await act(async () => {
        await user.click(statusSelect);
      });

      // Select 'Active' option
      const activeOption = screen.getByText('Active');
      await act(async () => {
        await user.click(activeOption);
      });

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          status: 'active',
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });

    it('should not include status parameter when "All Status" is selected', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Status should default to 'all' and not be included in API call
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });

    it('should reset to first page when changing status filter', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      const statusSelect = screen.getByDisplayValue('All Status');
      await act(async () => {
        await user.click(statusSelect);
      });

      const draftOption = screen.getByText('Draft');
      await act(async () => {
        await user.click(draftOption);
      });

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          status: 'draft',
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });
  });

  describe('Clear Filters Functionality', () => {
    it('should reset all filters when clear filters button is clicked', async () => {
      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      // Set some filters first
      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      await act(async () => {
        await user.type(searchInput, 'test search');
      });

      const statusSelect = screen.getByDisplayValue('All Status');
      await act(async () => {
        await user.click(statusSelect);
      });
      
      const activeOption = screen.getByText('Active');
      await act(async () => {
        await user.click(activeOption);
      });

      // Clear filters
      const clearButton = screen.getByText('Clear Filters');
      await act(async () => {
        await user.click(clearButton);
      });

      // Check that search input is cleared
      expect(searchInput).toHaveValue('');

      // Check that API is called with reset parameters
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          sortBy: 'created_at',
          sortOrder: 'desc'
        });
      });
    });
  });

  describe('Table Sorting', () => {
    it('should handle column sorting', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Find and click the name column header to sort
      const nameHeader = screen.getByText('Project Name');
      fireEvent.click(nameHeader);

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith({
          page: 1,
          limit: 10,
          sortBy: 'name',
          sortOrder: 'asc'
        });
      });
    });
  });

  describe('Error Handling', () => {
    it('should display error message when API call fails', async () => {
      mockProjectsService.getProjects.mockRejectedValue(new Error('API Error'));

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(mockMessage.error).toHaveBeenCalledWith('Failed to load projects');
      });
    });

    it('should show empty state when no projects match filters', async () => {
      mockProjectsService.getProjectsDebounced.mockResolvedValue({
        data: {
          projects: [],
          total: 0,
          page: 1,
          limit: 10
        },
        success: true,
        message: 'Success'
      });

      const user = userEvent.setup();
      
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      await act(async () => {
        await user.type(searchInput, 'nonexistent');
      });

      await waitFor(() => {
        expect(screen.getByText('No projects match your search criteria')).toBeInTheDocument();
      });
    });

    it('should show default empty state when no projects exist', async () => {
      mockProjectsService.getProjects.mockResolvedValue({
        data: {
          projects: [],
          total: 0,
          page: 1,
          limit: 10
        },
        success: true,
        message: 'Success'
      });

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByText('No projects found. Create your first project to get started.')).toBeInTheDocument();
      });
    });
  });

  describe('Pagination', () => {
    it('should handle pagination changes', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });

      // Simulate pagination change (this would normally be triggered by Ant Design Table)
      const tableComponent = screen.getByRole('table');
      
      // Mock pagination change event
      fireEvent.change(tableComponent, {
        target: { value: 2 }
      });

      // Note: In a real test, you'd need to interact with the actual pagination component
      // This is a simplified test to verify the handler exists
    });
  });

  describe('Cleanup', () => {
    it('should cancel pending searches on unmount', () => {
      const { unmount } = render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      unmount();

      expect(mockProjectsService.cancelPendingSearches).toHaveBeenCalled();
    });
  });

  describe('Loading States', () => {
    it('should show loading indicator during API calls', async () => {
      // Mock a delayed response
      mockProjectsService.getProjects.mockImplementation(
        () => new Promise(resolve => setTimeout(() => resolve(mockApiResponse), 100))
      );

      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      expect(screen.getByText('Loading...')).toBeInTheDocument();

      await waitFor(() => {
        expect(screen.getByText('Test Project 1')).toBeInTheDocument();
      });
    });

    it('should update projects count display correctly', async () => {
      render(
        <TestWrapper>
          <ProjectsListPage />
        </TestWrapper>
      );

      await waitFor(() => {
        expect(screen.getByText('3 projects found')).toBeInTheDocument();
      });
    });
  });
});