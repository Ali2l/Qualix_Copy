import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import ProjectsListPage from '../ProjectsListPage';
import { useAuth } from '../../../contexts/AuthContext';
import { projectsService } from '../../../services/projects';
import { message } from 'antd';
import ConfirmDialog from '../../../components/common/ConfirmDialog';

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
jest.mock('../../../components/common/ConfirmDialog', () => ({
    __esModule: true,
    default: {
        delete: jest.fn()
    }
}));

const mockUseAuth = useAuth as jest.MockedFunction<typeof useAuth>;
const mockProjectsService = projectsService as jest.Mocked<typeof projectsService>;
const mockMessage = message as jest.Mocked<typeof message>;
const mockConfirmDialog = ConfirmDialog.delete as jest.MockedFunction<typeof ConfirmDialog.delete>;

// Mock projects data
const mockProjects = [
    {
        id: '1',
        name: 'Test Project 1',
        description: 'First test project',
        status: 'active' as const,
        priority: 'medium' as const,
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
        priority: 'high' as const,
        tenant_id: 'tenant1',
        created_by: 'user1',
        created_at: '2024-01-02T00:00:00Z',
        updated_at: '2024-01-02T00:00:00Z',
        total_stories: 3,
        total_test_cases: 8,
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
    status: 'success' as const,
    message: 'Success'
};

// Test wrapper component
const TestWrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <BrowserRouter>
        {children}
    </BrowserRouter>
);

describe('ProjectsListPage - Delete Project Functionality', () => {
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
        mockProjectsService.getProjects.mockResolvedValue(mockApiResponse);
        mockProjectsService.getProjectsDebounced.mockResolvedValue(mockApiResponse);
        mockProjectsService.cancelPendingSearches.mockImplementation(() => { });
        mockProjectsService.deleteProject.mockResolvedValue({
            data: undefined,
            status: 'success' as const,
            message: 'Project deleted successfully'
        });
    });

    describe('Delete Button Visibility', () => {
        it('should show delete button for authorized roles', async () => {
            mockUseAuth.mockReturnValue({
                currentUser: {
                    uid: 'user1',
                    email: 'admin@example.com',
                    displayName: 'Admin User',
                    photoURL: null,
                    emailVerified: true,
                    getIdToken: jest.fn(),
                    getIdTokenResult: jest.fn()
                },
                hasAnyRole: jest.fn((roles) => roles.includes('tenant_admin')),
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
                const deleteButtons = screen.getAllByText('Delete');
                expect(deleteButtons).toHaveLength(mockProjects.length);
            });
        });

        it('should hide delete button for unauthorized roles', async () => {
            mockUseAuth.mockReturnValue({
                currentUser: {
                    uid: 'user1',
                    email: 'qa@example.com',
                    displayName: 'QA User',
                    photoURL: null,
                    emailVerified: true,
                    getIdToken: jest.fn(),
                    getIdTokenResult: jest.fn()
                },
                hasAnyRole: jest.fn(() => false),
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
                expect(screen.queryByText('Delete')).not.toBeInTheDocument();
            });
        });

        it('should call hasAnyRole with correct role parameters', async () => {
            const mockHasAnyRole = jest.fn().mockReturnValue(true);
            mockUseAuth.mockReturnValue({
                currentUser: { uid: 'user1', email: 'admin@example.com' },
                hasAnyRole: mockHasAnyRole,
                loading: false,
                signOut: jest.fn()
            });

            render(
                <TestWrapper>
                    <ProjectsListPage />
                </TestWrapper>
            );

            await waitFor(() => {
                expect(mockHasAnyRole).toHaveBeenCalledWith(['tenant_admin', 'super_admin']);
            });
        });
    });

    describe('Delete Confirmation Dialog', () => {
        it('should show confirmation dialog when delete button is clicked', async () => {
            const user = userEvent.setup();
            mockUseAuth.mockReturnValue({
                currentUser: { uid: 'user1', email: 'admin@example.com' },
                hasAnyRole: jest.fn((roles) => roles.includes('tenant_admin')),
                loading: false,
                signOut: jest.fn()
            });

            render(
                <TestWrapper>
                    <ProjectsListPage />
                </TestWrapper>
            );

            await waitFor(() => {
                expect(screen.getAllByText('Delete')).toHaveLength(mockProjects.length);
            });

            const deleteButtons = screen.getAllByText('Delete');
            await act(async () => {
                await user.click(deleteButtons[0]);
            });

            expect(mockConfirmDialog).toHaveBeenCalledWith({
                title: 'Delete Project',
                content: expect.any(Object),
                okText: 'Delete Project',
                cancelText: 'Cancel',
                onConfirm: expect.any(Function)
            });
        });
    });

    describe('Delete Process', () => {
        it('should delete project successfully and refresh list', async () => {
            const user = userEvent.setup();
            let confirmCallback: (() => Promise<void>) | undefined;

            mockConfirmDialog.mockImplementation(({ onConfirm }) => {
                confirmCallback = onConfirm;
            });

            mockUseAuth.mockReturnValue({
                currentUser: { uid: 'user1', email: 'admin@example.com' },
                hasAnyRole: jest.fn((roles) => roles.includes('tenant_admin')),
                loading: false,
                signOut: jest.fn()
            });

            render(
                <TestWrapper>
                    <ProjectsListPage />
                </TestWrapper>
            );

            await waitFor(() => {
                expect(screen.getAllByText('Delete')).toHaveLength(mockProjects.length);
            });

            // Click delete button
            const deleteButtons = screen.getAllByText('Delete');
            await act(async () => {
                await user.click(deleteButtons[0]);
            });

            // Confirm deletion
            expect(confirmCallback).toBeDefined();
            await act(async () => {
                await confirmCallback!();
            });

            // Verify API call
            expect(mockProjectsService.deleteProject).toHaveBeenCalledWith('1');

            // Verify success message
            await waitFor(() => {
                expect(mockMessage.success).toHaveBeenCalledWith('Project "Test Project 1" has been deleted successfully');
            });

            // Verify projects list is refreshed
            expect(mockProjectsService.getProjects).toHaveBeenCalledTimes(2); // Initial load + refresh after delete
        });

        it('should handle delete failure with error message', async () => {
            const user = userEvent.setup();
            let confirmCallback: (() => Promise<void>) | undefined;

            mockConfirmDialog.mockImplementation(({ onConfirm }) => {
                confirmCallback = onConfirm;
            });

            mockProjectsService.deleteProject.mockRejectedValue(new Error('Delete failed'));

            mockUseAuth.mockReturnValue({
                currentUser: { uid: 'user1', email: 'admin@example.com' },
                hasAnyRole: jest.fn((roles) => roles.includes('tenant_admin')),
                loading: false,
                signOut: jest.fn()
            });

            render(
                <TestWrapper>
                    <ProjectsListPage />
                </TestWrapper>
            );

            await waitFor(() => {
                expect(screen.getAllByText('Delete')).toHaveLength(mockProjects.length);
            });

            // Click delete button
            const deleteButtons = screen.getAllByText('Delete');
            await act(async () => {
                await user.click(deleteButtons[0]);
            });

            // Confirm deletion
            expect(confirmCallback).toBeDefined();
            await act(async () => {
                await confirmCallback!();
            });

            // Verify error message
            await waitFor(() => {
                expect(mockMessage.error).toHaveBeenCalledWith('Delete failed');
            });

            // Verify no success message
            expect(mockMessage.success).not.toHaveBeenCalled();
        });
    });

});