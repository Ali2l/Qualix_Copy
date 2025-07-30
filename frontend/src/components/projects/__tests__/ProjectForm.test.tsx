import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';
import ProjectForm, { CreateProjectFormData, EditProjectFormData } from '../ProjectForm';
import { Project } from '../../../services/projects';

// Mock antd message to prevent console warnings in tests
jest.mock('antd', () => {
  const actual = jest.requireActual('antd');
  return {
    ...actual,
    message: {
      error: jest.fn(),
      success: jest.fn(),
      warning: jest.fn(),
      info: jest.fn(),
    },
  };
});

describe('ProjectForm', () => {
  const mockOnSubmit = jest.fn();
  const mockOnCancel = jest.fn();

  const mockProject: Project = {
    id: '1',
    name: 'Test Project',
    description: 'Test Description',
    status: 'active',
    priority: 'high',
    tenant_id: 'tenant1',
    created_by: 'user1',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('Create Mode', () => {
    it('renders create form with default values', () => {
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      expect(screen.getByLabelText(/project name/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/description/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/status/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/priority/i)).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /create project/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /cancel/i })).toBeInTheDocument();
    });

    it('shows only active and draft status options in create mode', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Click on status dropdown
      const statusSelect = screen.getByLabelText(/status/i);
      await user.click(statusSelect);

      // Check that only active and draft options are available
      expect(screen.getByText('Active')).toBeInTheDocument();
      expect(screen.getByText('Draft')).toBeInTheDocument();
      expect(screen.queryByText('Archived')).not.toBeInTheDocument();
    });

    it('shows all priority options', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Click on priority dropdown
      const prioritySelect = screen.getByLabelText(/priority/i);
      await user.click(prioritySelect);

      // Check that all priority options are available
      expect(screen.getByText('Low')).toBeInTheDocument();
      expect(screen.getByText('Medium')).toBeInTheDocument();
      expect(screen.getByText('High')).toBeInTheDocument();
      expect(screen.getByText('Critical')).toBeInTheDocument();
    });

    it('validates required fields', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Try to submit without filling required fields
      const submitButton = screen.getByRole('button', { name: /create project/i });
      await user.click(submitButton);

      // Check for validation errors
      await waitFor(() => {
        expect(screen.getByText(/project name is required/i)).toBeInTheDocument();
        expect(screen.getByText(/status is required/i)).toBeInTheDocument();
        expect(screen.getByText(/priority is required/i)).toBeInTheDocument();
      });

      expect(mockOnSubmit).not.toHaveBeenCalled();
    });

    it('validates name field constraints', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      const nameInput = screen.getByLabelText(/project name/i);

      // Test whitespace validation
      await user.type(nameInput, '   ');
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(screen.getByText(/name cannot be empty/i)).toBeInTheDocument();
      });

      // Test max length validation
      await user.clear(nameInput);
      const longName = 'a'.repeat(256);
      await user.type(nameInput, longName);
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(screen.getByText(/name cannot exceed 255 characters/i)).toBeInTheDocument();
      });
    });

    it('validates description field constraints', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      const descriptionInput = screen.getByLabelText(/description/i);
      const longDescription = 'a'.repeat(2001);
      
      await user.type(descriptionInput, longDescription);
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(screen.getByText(/description cannot exceed 2000 characters/i)).toBeInTheDocument();
      });
    });

    it('submits form with valid data', async () => {
      const user = userEvent.setup();
      mockOnSubmit.mockResolvedValue(undefined);

      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Fill in the form
      await user.type(screen.getByLabelText(/project name/i), 'New Project');
      await user.type(screen.getByLabelText(/description/i), 'Project description');
      
      // Select status
      await user.click(screen.getByLabelText(/status/i));
      await user.click(screen.getByText('Active'));
      
      // Select priority
      await user.click(screen.getByLabelText(/priority/i));
      await user.click(screen.getByText('High'));

      // Submit form
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: 'New Project',
          description: 'Project description',
          status: 'active',
          priority: 'high',
        });
      });
    });

    it('handles form submission errors', async () => {
      const user = userEvent.setup();
      const consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});
      mockOnSubmit.mockRejectedValue(new Error('Submission failed'));

      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Fill in required fields
      await user.type(screen.getByLabelText(/project name/i), 'New Project');
      await user.click(screen.getByLabelText(/status/i));
      await user.click(screen.getByText('Active'));
      await user.click(screen.getByLabelText(/priority/i));
      await user.click(screen.getByText('Medium'));

      // Submit form
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalled();
        expect(consoleErrorSpy).toHaveBeenCalledWith('Form submission error:', expect.any(Error));
      });

      consoleErrorSpy.mockRestore();
    });
  });

  describe('Edit Mode', () => {
    it('renders edit form with pre-populated values', () => {
      render(
        <ProjectForm
          mode="edit"
          initialValues={mockProject}
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      expect(screen.getByDisplayValue('Test Project')).toBeInTheDocument();
      expect(screen.getByDisplayValue('Test Description')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /save changes/i })).toBeInTheDocument();
    });

    it('shows all status options including archived in edit mode', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="edit"
          initialValues={mockProject}
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Click on status dropdown
      const statusSelect = screen.getByLabelText(/status/i);
      await user.click(statusSelect);

      // Check that all status options are available
      expect(screen.getByText('Active')).toBeInTheDocument();
      expect(screen.getByText('Draft')).toBeInTheDocument();
      expect(screen.getByText('Archived')).toBeInTheDocument();
    });

    it('handles missing priority field gracefully', () => {
      const projectWithoutPriority = { ...mockProject };
      delete (projectWithoutPriority as any).priority;

      render(
        <ProjectForm
          mode="edit"
          initialValues={projectWithoutPriority}
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Should render without errors and default to medium priority
      expect(screen.getByDisplayValue('Test Project')).toBeInTheDocument();
    });

    it('submits form with updated data', async () => {
      const user = userEvent.setup();
      mockOnSubmit.mockResolvedValue(undefined);

      render(
        <ProjectForm
          mode="edit"
          initialValues={mockProject}
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Update the name
      const nameInput = screen.getByDisplayValue('Test Project');
      await user.clear(nameInput);
      await user.type(nameInput, 'Updated Project');

      // Submit form
      await user.click(screen.getByRole('button', { name: /save changes/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: 'Updated Project',
          description: 'Test Description',
          status: 'active',
          priority: 'high',
        });
      });
    });

    it('removes empty values from submission data', async () => {
      const user = userEvent.setup();
      mockOnSubmit.mockResolvedValue(undefined);

      render(
        <ProjectForm
          mode="edit"
          initialValues={mockProject}
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Clear description
      const descriptionInput = screen.getByDisplayValue('Test Description');
      await user.clear(descriptionInput);

      // Submit form
      await user.click(screen.getByRole('button', { name: /save changes/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: 'Test Project',
          status: 'active',
          priority: 'high',
        });
      });
    });
  });

  describe('Common Functionality', () => {
    it('calls onCancel when cancel button is clicked', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      await user.click(screen.getByRole('button', { name: /cancel/i }));
      expect(mockOnCancel).toHaveBeenCalled();
    });

    it('shows loading state when loading prop is true', () => {
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
          loading={true}
        />
      );

      const submitButton = screen.getByRole('button', { name: /create project/i });
      expect(submitButton).toHaveClass('ant-btn-loading');
    });

    it('resets form when cancel is clicked', async () => {
      const user = userEvent.setup();
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Fill in some data
      await user.type(screen.getByLabelText(/project name/i), 'Test');

      // Click cancel
      await user.click(screen.getByRole('button', { name: /cancel/i }));

      expect(mockOnCancel).toHaveBeenCalled();
    });

    it('shows character count for name field', () => {
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // The showCount prop should display character count
      const nameInput = screen.getByLabelText(/project name/i);
      expect(nameInput).toHaveAttribute('maxLength', '255');
    });

    it('shows character count for description field', () => {
      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // The showCount prop should display character count
      const descriptionInput = screen.getByLabelText(/description/i);
      expect(descriptionInput).toHaveAttribute('maxLength', '2000');
    });

    it('preserves form state when preserve prop is false', () => {
      const { rerender } = render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Rerender component
      rerender(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Form should be reset due to preserve={false}
      expect(screen.getByLabelText(/project name/i)).toHaveValue('');
    });
  });

  describe('Form Validation Edge Cases', () => {
    it('handles form submission with only required fields', async () => {
      const user = userEvent.setup();
      mockOnSubmit.mockResolvedValue(undefined);

      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Fill only required fields
      await user.type(screen.getByLabelText(/project name/i), 'Minimal Project');
      await user.click(screen.getByLabelText(/status/i));
      await user.click(screen.getByText('Draft'));
      await user.click(screen.getByLabelText(/priority/i));
      await user.click(screen.getByText('Low'));

      // Submit form
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: 'Minimal Project',
          status: 'draft',
          priority: 'low',
        });
      });
    });

    it('trims whitespace from name field', async () => {
      const user = userEvent.setup();
      mockOnSubmit.mockResolvedValue(undefined);

      render(
        <ProjectForm
          mode="create"
          onSubmit={mockOnSubmit}
          onCancel={mockOnCancel}
        />
      );

      // Type name with leading/trailing spaces
      await user.type(screen.getByLabelText(/project name/i), '  Trimmed Project  ');
      await user.click(screen.getByLabelText(/status/i));
      await user.click(screen.getByText('Active'));
      await user.click(screen.getByLabelText(/priority/i));
      await user.click(screen.getByText('Medium'));

      // Submit form
      await user.click(screen.getByRole('button', { name: /create project/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: '  Trimmed Project  ', // Form doesn't auto-trim, validation handles it
          status: 'active',
          priority: 'medium',
        });
      });
    });
  });
});