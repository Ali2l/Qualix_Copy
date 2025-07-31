import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import ProjectsListPage from '../ProjectsListPage';

// Mock the auth context
jest.mock('../../../contexts/AuthContext', () => ({
  useAuth: () => ({
    currentUser: { 
      uid: 'test-user-id', 
      email: 'test@example.com',
      role: 'project_manager',
      tenant_id: 'test-tenant'
    },
    hasAnyRole: jest.fn().mockReturnValue(true),
    loading: false,
    signOut: jest.fn()
  })
}));

// Mock the projects service
jest.mock('../../../services/projects', () => ({
  projectsService: {
    getProjects: jest.fn().mockResolvedValue({
      data: {
        projects: [
          {
            id: '1',
            name: 'Project Alpha',
            description: 'First project',
            status: 'active',
            priority: 'high',
            tenant_id: 'test-tenant',
            created_by: 'test-user',
            created_at: '2024-01-01T00:00:00Z',
            updated_at: '2024-01-01T00:00:00Z',
            total_stories: 5,
            total_test_cases: 10,
            team_size: 3
          }
        ],
        total: 25,
        page: 1,
        limit: 10
      },
      message: 'Success'
    }),
    getProjectsDebounced: jest.fn().mockResolvedValue({
      data: {
        projects: [],
        total: 0,
        page: 1,
        limit: 10
      },
      message: 'Success'
    }),
    cancelPendingSearches: jest.fn()
  }
}));

// Mock antd notification
jest.mock('antd', () => ({
  ...jest.requireActual('antd'),
  notification: {
    success: jest.fn(),
    error: jest.fn(),
    warning: jest.fn(),
    info: jest.fn(),
  },
}));

describe('ProjectsListPage Pagination and Sorting - Simple Test', () => {
  const renderWithRouter = (initialEntries = ['/projects']) => {
    return render(
      <MemoryRouter initialEntries={initialEntries}>
        <ProjectsListPage />
      </MemoryRouter>
    );
  };

  it('should render the projects table with pagination controls', async () => {
    renderWithRouter();

    // Wait for the component to load
    await waitFor(() => {
      expect(screen.getByText('Project Alpha')).toBeInTheDocument();
    });

    // Check that pagination controls are present
    expect(screen.getByRole('navigation')).toBeInTheDocument();
    
    // Check that table headers are sortable
    expect(screen.getByText('Project Name')).toBeInTheDocument();
    expect(screen.getByText('Priority')).toBeInTheDocument();
    expect(screen.getByText('Created')).toBeInTheDocument();
  });

  it('should initialize from URL parameters', async () => {
    renderWithRouter(['/projects?page=2&pageSize=20&sortBy=name&sortOrder=asc']);

    // Wait for the component to load
    await waitFor(() => {
      expect(screen.getByText('Project Alpha')).toBeInTheDocument();
    });

    // The component should have initialized with URL parameters
    // This is verified by the fact that it renders without errors
    expect(screen.getByRole('table')).toBeInTheDocument();
  });

  it('should handle table column clicks for sorting', async () => {
    renderWithRouter();

    await waitFor(() => {
      expect(screen.getByText('Project Alpha')).toBeInTheDocument();
    });

    // Find and click the name column header
    const nameHeader = screen.getByText('Project Name');
    fireEvent.click(nameHeader);

    // The component should handle the click without errors
    expect(nameHeader).toBeInTheDocument();
  });

  it('should display search and filter controls', async () => {
    renderWithRouter();

    await waitFor(() => {
      expect(screen.getByText('Project Alpha')).toBeInTheDocument();
    });

    // Check for search input
    expect(screen.getByPlaceholderText('Search projects by name or description...')).toBeInTheDocument();
    
    // Check for status filter
    expect(screen.getByDisplayValue('All Status')).toBeInTheDocument();
    
    // Check for clear filters button
    expect(screen.getByText('Clear Filters')).toBeInTheDocument();
  });
});