import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import ProjectsListPage from '../ProjectsListPage';

// Mock all dependencies to avoid import issues
jest.mock('../../../contexts/AuthContext', () => ({
  useAuth: () => ({
    currentUser: { uid: 'user1', email: 'admin@example.com' },
    hasAnyRole: (roles: string[]) => roles.includes('tenant_admin'),
    loading: false,
    signOut: jest.fn()
  })
}));

jest.mock('../../../services/projects', () => ({
  projectsService: {
    getProjects: jest.fn().mockResolvedValue({
      data: {
        projects: [
          {
            id: '1',
            name: 'Test Project',
            description: 'Test description',
            status: 'active',
            priority: 'medium',
            tenant_id: 'tenant1',
            created_by: 'user1',
            created_at: '2024-01-01T00:00:00Z',
            updated_at: '2024-01-01T00:00:00Z',
            total_stories: 5,
            total_test_cases: 10,
            team_size: 3
          }
        ],
        total: 1,
        page: 1,
        limit: 10
      },
      success: true,
      message: 'Success'
    }),
    getProjectsDebounced: jest.fn().mockResolvedValue({
      data: { projects: [], total: 0, page: 1, limit: 10 },
      success: true,
      message: 'Success'
    }),
    cancelPendingSearches: jest.fn(),
    deleteProject: jest.fn().mockResolvedValue({
      data: undefined,
      success: true,
      message: 'Project deleted successfully'
    })
  }
}));

jest.mock('../../../components/common/ConfirmDialog', () => ({
  __esModule: true,
  default: {
    delete: jest.fn()
  }
}));

jest.mock('antd', () => ({
  ...jest.requireActual('antd'),
  message: {
    success: jest.fn(),
    error: jest.fn()
  }
}));

// Test wrapper
const TestWrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <BrowserRouter>
    {children}
  </BrowserRouter>
);

describe('ProjectsListPage Delete Functionality', () => {
  it('should render delete button for authorized users', async () => {
    render(
      <TestWrapper>
        <ProjectsListPage />
      </TestWrapper>
    );

    // Wait for the component to load
    await waitFor(() => {
      expect(screen.getByText('Test Project')).toBeInTheDocument();
    });

    // Check if delete button is present
    expect(screen.getByText('Delete')).toBeInTheDocument();
  });

  it('should have delete button with danger styling', async () => {
    render(
      <TestWrapper>
        <ProjectsListPage />
      </TestWrapper>
    );

    await waitFor(() => {
      expect(screen.getByText('Test Project')).toBeInTheDocument();
    });

    const deleteButton = screen.getByText('Delete');
    expect(deleteButton).toHaveClass('ant-btn-dangerous');
  });
});