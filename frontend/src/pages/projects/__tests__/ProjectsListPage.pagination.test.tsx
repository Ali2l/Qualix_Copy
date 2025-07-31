import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import ProjectsListPage from '../ProjectsListPage';
import { useAuth } from '../../../contexts/AuthContext';
import { projectsService } from '../../../services/projects';

// Mock the services
jest.mock('../../../contexts/AuthContext', () => ({
  useAuth: jest.fn()
}));
jest.mock('../../../services/projects');
jest.mock('../../../services/api');
jest.mock('antd', () => ({
  ...jest.requireActual('antd'),
  notification: {
    success: jest.fn(),
    error: jest.fn(),
    warning: jest.fn(),
    info: jest.fn(),
  },
}));

const mockUseAuth = useAuth as jest.MockedFunction<typeof useAuth>;

// Mock project data
const mockProjects = [
  {
    id: '1',
    name: 'Project Alpha',
    description: 'First project',
    status: 'active' as const,
    priority: 'high' as const,
    tenant_id: 'test-tenant',
    created_by: 'test-user',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
    total_stories: 5,
    total_test_cases: 10,
    team_size: 3
  },
  {
    id: '2',
    name: 'Project Beta',
    description: 'Second project',
    status: 'draft' as const,
    priority: 'medium' as const,
    tenant_id: 'test-tenant',
    created_by: 'test-user',
    created_at: '2024-01-02T00:00:00Z',
    updated_at: '2024-01-02T00:00:00Z',
    total_stories: 3,
    total_test_cases: 6,
    team_size: 2
  },
  {
    id: '3',
    name: 'Project Gamma',
    description: 'Third project',
    status: 'active' as const,
    priority: 'low' as const,
    tenant_id: 'test-tenant',
    created_by: 'test-user',
    created_at: '2024-01-03T00:00:00Z',
    updated_at: '2024-01-03T00:00:00Z',
    total_stories: 8,
    total_test_cases: 15,
    team_size: 5
  }
];

const mockProjectsService = projectsService as jest.Mocked<typeof projectsService>;

describe('ProjectsListPage Pagination and Sorting', () => {
  beforeEach(() => {
    jest.clearAllMocks();

    // Default auth mock
    mockUseAuth.mockReturnValue({
      currentUser: {
        uid: 'test-user-id',
        email: 'test@example.com',
        role: 'project_manager',
        tenantId: 'test-tenant'
      },
      hasAnyRole: jest.fn().mockReturnValue(true),
      loading: false,
      signOut: jest.fn()
    });

    // Default mock response
    mockProjectsService.getProjects.mockResolvedValue({
      data: {
        projects: mockProjects,
        total: 25,
        page: 1,
        limit: 10
      },
      message: 'Success',
      status: 'success'
    });

    mockProjectsService.getProjectsDebounced.mockResolvedValue({
      data: {
        projects: mockProjects,
        total: 25,
        page: 1,
        limit: 10
      },
      message: 'Success',
      status: 'success'
    });

    mockProjectsService.cancelPendingSearches.mockImplementation(() => { });
  });

  const renderWithRouter = (initialEntries = ['/projects']) => {
    return render(
      <MemoryRouter initialEntries={initialEntries}>
        <ProjectsListPage />
      </MemoryRouter>
    );
  };

  describe('Pagination', () => {
    it('should display pagination controls with correct options', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Check pagination controls are present
      expect(screen.getByRole('navigation')).toBeInTheDocument();

      // Check page size selector
      const pageSizeSelector = screen.getByTitle('10 / page');
      expect(pageSizeSelector).toBeInTheDocument();

      // Check total count display
      expect(screen.getByText(/1-3 of 25 projects/)).toBeInTheDocument();
    });

    it('should handle page size changes', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Click on page size selector
      const pageSizeSelector = screen.getByTitle('10 / page');
      fireEvent.mouseDown(pageSizeSelector);

      // Select 20 per page
      await waitFor(() => {
        const option20 = screen.getByText('20 / page');
        fireEvent.click(option20);
      });

      // Verify API was called with new page size
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 1,
            limit: 20
          })
        );
      });
    });

    it('should handle page navigation', async () => {
      // Mock response with more pages
      mockProjectsService.getProjects.mockResolvedValue({
        data: {
          projects: mockProjects,
          total: 25,
          page: 1,
          limit: 10
        },
        message: 'Success',
        status: 'success'
      });

      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Find and click next page button
      const nextButton = screen.getByTitle('Next Page');
      fireEvent.click(nextButton);

      // Verify API was called with page 2
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 2,
            limit: 10
          })
        );
      });
    });

    it('should handle quick jump to page', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Find the quick jumper input
      const jumpInput = screen.getByPlaceholderText('');
      fireEvent.change(jumpInput, { target: { value: '3' } });
      fireEvent.keyDown(jumpInput, { key: 'Enter', code: 'Enter' });

      // Verify API was called with page 3
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 3,
            limit: 10
          })
        );
      });
    });
  });

  describe('Sorting', () => {
    it('should handle column sorting by name', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Find and click the name column header to sort
      const nameHeader = screen.getByText('Project Name');
      fireEvent.click(nameHeader);

      // Verify API was called with name sorting
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });
    });

    it('should handle column sorting by priority', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Find and click the priority column header to sort
      const priorityHeader = screen.getByText('Priority');
      fireEvent.click(priorityHeader);

      // Verify API was called with priority sorting
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'priority',
            sortOrder: 'asc'
          })
        );
      });
    });

    it('should handle column sorting by created date', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Find and click the created column header to sort
      const createdHeader = screen.getByText('Created');
      fireEvent.click(createdHeader);

      // Verify API was called with created_at sorting
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'created_at',
            sortOrder: 'asc'
          })
        );
      });
    });

    it('should toggle sort order on repeated clicks', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      const nameHeader = screen.getByText('Project Name');

      // First click - ascending
      fireEvent.click(nameHeader);

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });

      // Second click - descending
      fireEvent.click(nameHeader);

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'name',
            sortOrder: 'desc'
          })
        );
      });
    });
  });

  describe('URL Parameter Persistence', () => {
    it('should initialize state from URL parameters', async () => {
      renderWithRouter(['/projects?page=2&pageSize=20&search=alpha&status=active&sortBy=name&sortOrder=asc']);

      // Verify API was called with URL parameters
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 2,
            limit: 20,
            search: 'alpha',
            status: 'active',
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });
    });

    it('should update URL when pagination changes', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Click next page
      const nextButton = screen.getByTitle('Next Page');
      fireEvent.click(nextButton);

      // Check that URL was updated (we can't directly test URL in JSDOM, but we can verify the API call)
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 2
          })
        );
      });
    });

    it('should update URL when sorting changes', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Click name header to sort
      const nameHeader = screen.getByText('Project Name');
      fireEvent.click(nameHeader);

      // Verify API was called with sorting parameters
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });
    });

    it('should update URL when filters change', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Change search filter
      const searchInput = screen.getByPlaceholderText('Search projects by name or description...');
      fireEvent.change(searchInput, { target: { value: 'test search' } });

      // Verify API was called with search parameter
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            search: 'test search',
            page: 1 // Should reset to page 1
          })
        );
      });
    });

    it('should clear URL parameters when filters are cleared', async () => {
      renderWithRouter(['/projects?page=2&search=test&status=active']);

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Click clear filters button
      const clearButton = screen.getByText('Clear Filters');
      fireEvent.click(clearButton);

      // Verify API was called with default parameters
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 1,
            limit: 10,
            search: '',
            status: 'all',
            sortBy: 'created_at',
            sortOrder: 'desc'
          })
        );
      });
    });
  });

  describe('Combined Pagination and Sorting', () => {
    it('should maintain sorting when changing pages', async () => {
      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // First sort by name
      const nameHeader = screen.getByText('Project Name');
      fireEvent.click(nameHeader);

      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });

      // Then change page
      const nextButton = screen.getByTitle('Next Page');
      fireEvent.click(nextButton);

      // Verify sorting is maintained
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 2,
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });
    });

    it('should reset to page 1 when sorting changes', async () => {
      // Start on page 2
      renderWithRouter(['/projects?page=2']);

      await waitFor(() => {
        expect(screen.getByText('Project Alpha')).toBeInTheDocument();
      });

      // Change sorting
      const nameHeader = screen.getByText('Project Name');
      fireEvent.click(nameHeader);

      // Verify page was reset to 1
      await waitFor(() => {
        expect(mockProjectsService.getProjects).toHaveBeenCalledWith(
          expect.objectContaining({
            page: 1,
            sortBy: 'name',
            sortOrder: 'asc'
          })
        );
      });
    });
  });

  describe('Error Handling', () => {
    it('should handle pagination errors gracefully', async () => {
      mockProjectsService.getProjects.mockRejectedValueOnce(new Error('Network error'));

      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText(/Failed to Load Projects/)).toBeInTheDocument();
      });

      // Try to change page - should show error
      const nextButton = screen.getByTitle('Next Page');
      fireEvent.click(nextButton);

      await waitFor(() => {
        expect(screen.getByText(/Failed to Load Projects/)).toBeInTheDocument();
      });
    });

    it('should handle sorting errors gracefully', async () => {
      mockProjectsService.getProjects.mockRejectedValueOnce(new Error('Sort error'));

      renderWithRouter();

      await waitFor(() => {
        expect(screen.getByText(/Failed to Load Projects/)).toBeInTheDocument();
      });

      // Try to sort - should show error
      const nameHeader = screen.getByText('Project Name');
      fireEvent.click(nameHeader);

      await waitFor(() => {
        expect(screen.getByText(/Failed to Load Projects/)).toBeInTheDocument();
      });
    });
  });
});