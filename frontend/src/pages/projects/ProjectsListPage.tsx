import React, { useState, useEffect, useCallback } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Button, Table, Space, Tag, message, Spin, Input, Select, Row, Col, Empty, Drawer, Alert, Tooltip, Skeleton, notification } from 'antd';
import type { SortOrder } from 'antd/es/table/interface';
import { PlusOutlined, EyeOutlined, EditOutlined, DeleteOutlined, SearchOutlined, InfoCircleOutlined, ReloadOutlined, ExclamationCircleOutlined } from '@ant-design/icons';
import { useSearchParams } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { projectsService, Project, GetProjectsParams } from '../../services/projects';
import ProjectForm, { CreateProjectFormData, EditProjectFormData } from '../../components/projects/ProjectForm';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import RequireRole from '../../components/auth/RequireRole';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import { ApiError } from '../../services/api';

const ProjectsListPageContent: React.FC = () => {
  const { currentUser } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [initialLoading, setInitialLoading] = useState(true);
  
  // Initialize state from URL parameters
  const getInitialPagination = () => ({
    current: parseInt(searchParams.get('page') || '1', 10),
    pageSize: parseInt(searchParams.get('pageSize') || '10', 10),
    total: 0
  });
  
  const getInitialFilters = () => ({
    search: searchParams.get('search') || '',
    status: (searchParams.get('status') as 'all' | 'active' | 'draft' | 'archived') || 'all',
    sortBy: (searchParams.get('sortBy') as 'name' | 'created_at' | 'updated_at' | 'priority') || 'created_at',
    sortOrder: (searchParams.get('sortOrder') as 'asc' | 'desc') || 'desc'
  });
  
  const [pagination, setPagination] = useState(getInitialPagination);
  const [filters, setFilters] = useState(getInitialFilters);

  // Drawer state with loading indicators
  const [drawers, setDrawers] = useState({
    create: false,
    edit: false
  });
  
  // Loading states for different operations
  const [loadingStates, setLoadingStates] = useState({
    table: false,
    form: false,
    delete: new Set<string>(), // Track delete operations by project ID
    drawer: {
      create: false,
      edit: false
    }
  });
  
  // Error states for different operations
  const [errorStates, setErrorStates] = useState({
    fetch: null as string | null,
    form: null as string | null,
    network: false,
    retryCount: 0
  });
  
  // Selected project for editing
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);

  // Update URL parameters when state changes
  const updateUrlParams = useCallback((newPagination?: any, newFilters?: any) => {
    const currentPagination = newPagination || pagination;
    const currentFilters = newFilters || filters;
    
    const params = new URLSearchParams();
    
    // Add pagination parameters
    if (currentPagination.current !== 1) {
      params.set('page', currentPagination.current.toString());
    }
    if (currentPagination.pageSize !== 10) {
      params.set('pageSize', currentPagination.pageSize.toString());
    }
    
    // Add filter parameters
    if (currentFilters.search) {
      params.set('search', currentFilters.search);
    }
    if (currentFilters.status !== 'all') {
      params.set('status', currentFilters.status);
    }
    if (currentFilters.sortBy !== 'created_at') {
      params.set('sortBy', currentFilters.sortBy);
    }
    if (currentFilters.sortOrder !== 'desc') {
      params.set('sortOrder', currentFilters.sortOrder);
    }
    
    setSearchParams(params);
  }, [pagination, filters, setSearchParams]);

  // Error handling utilities
  const handleApiError = useCallback((error: any, context: string, showNotification = true) => {
    console.error(`${context} error:`, error);
    
    let errorMessage = 'An unexpected error occurred';
    let errorType: 'error' | 'warning' | 'info' = 'error';
    let shouldRetry = false;
    
    // Handle different error types
    if (error?.code === 'NETWORK_ERROR' || error?.message?.includes('Network Error')) {
      errorMessage = 'Network connection failed. Please check your internet connection.';
      errorType = 'warning';
      shouldRetry = true;
      setErrorStates(prev => ({ ...prev, network: true }));
    } else if (error?.response?.status === 401 || error?.code === 'UNAUTHORIZED') {
      errorMessage = 'Your session has expired. Please log in again.';
      errorType = 'warning';
      // Redirect to login or refresh token
      setTimeout(() => {
        window.location.href = '/login';
      }, 2000);
    } else if (error?.response?.status === 403 || error?.code === 'FORBIDDEN') {
      errorMessage = 'You don\'t have permission to perform this action. Contact your administrator.';
      errorType = 'warning';
    } else if (error?.response?.status === 404 || error?.code === 'NOT_FOUND') {
      errorMessage = 'The requested resource was not found. It may have been deleted.';
      errorType = 'info';
    } else if (error?.response?.status === 422 || error?.code === 'VALIDATION_ERROR') {
      errorMessage = error?.message || 'Please check your input and try again.';
      errorType = 'warning';
    } else if (error?.response?.status >= 500 || error?.code === 'SERVER_ERROR') {
      errorMessage = 'Server error occurred. Please try again later.';
      errorType = 'error';
      shouldRetry = true;
    } else if (error?.message) {
      errorMessage = error.message;
    }

    if (showNotification) {
      if (shouldRetry && errorStates.retryCount < 3) {
        notification[errorType]({
          message: 'Error',
          description: errorMessage,
          duration: 6,
          btn: (
            <Button 
              type="primary" 
              size="small" 
              onClick={() => handleRetry(context)}
              icon={<ReloadOutlined />}
            >
              Retry
            </Button>
          ),
        });
      } else {
        notification[errorType]({
          message: 'Error',
          description: errorMessage,
          duration: 5,
        });
      }
    }

    return { errorMessage, errorType, shouldRetry };
  }, [errorStates.retryCount]);

  // Retry mechanism
  const handleRetry = useCallback((context: string) => {
    setErrorStates(prev => ({ 
      ...prev, 
      retryCount: prev.retryCount + 1,
      network: false 
    }));

    switch (context) {
      case 'fetch':
        fetchProjects();
        break;
      default:
        // Refresh the page as fallback
        window.location.reload();
    }
  }, []);

  // Reset error states
  const resetErrors = useCallback(() => {
    setErrorStates({
      fetch: null,
      form: null,
      network: false,
      retryCount: 0
    });
  }, []);

  // Fetch projects from API with filters
  const fetchProjects = useCallback(async (
    page = pagination.current, 
    limit = pagination.pageSize,
    searchTerm = filters.search,
    statusFilter = filters.status,
    sortBy = filters.sortBy,
    sortOrder = filters.sortOrder,
    isInitialLoad = false
  ) => {
    try {
      // Reset previous errors
      setErrorStates(prev => ({ ...prev, fetch: null }));
      
      // Set appropriate loading states
      if (isInitialLoad) {
        setInitialLoading(true);
      } else {
        setLoadingStates(prev => ({ ...prev, table: true }));
      }
      setLoading(true);
      
      const params: GetProjectsParams = {
        page,
        limit,
        sortBy,
        sortOrder
      };
      
      // Add search term if provided
      if (searchTerm && searchTerm.trim()) {
        params.search = searchTerm.trim();
      }
      
      // Add status filter if not 'all'
      if (statusFilter && statusFilter !== 'all') {
        params.status = statusFilter;
      }
      
      // Use debounced search for real-time filtering when search term is present
      const response = searchTerm && searchTerm.trim() 
        ? await projectsService.getProjectsDebounced(params)
        : await projectsService.getProjects(params);
      
      if (response.data) {
        setProjects(response.data);
        setPagination({
          current: page,
          pageSize: limit,
          total: response.total || response.data.length
        });
        
        // Reset retry count on successful fetch
        setErrorStates(prev => ({ ...prev, retryCount: 0, network: false }));
      } else {
        throw new Error('Failed to load projects');
      }
    } catch (error: any) {
      const { errorMessage } = handleApiError(error, 'fetch', true);
      
      // Set error state for UI display
      setErrorStates(prev => ({ ...prev, fetch: errorMessage }));
      
      // Set empty state on error but preserve existing data if it's a network error
      if (!error?.code?.includes('NETWORK') && !errorStates.network) {
        setProjects([]);
        setPagination(prev => ({ ...prev, total: 0 }));
      }
    } finally {
      setLoading(false);
      setInitialLoading(false);
      setLoadingStates(prev => ({ ...prev, table: false }));
    }
  }, [pagination.current, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder, handleApiError, errorStates.network]);

  // Sync state with URL parameters on mount and URL changes
  useEffect(() => {
    const urlPagination = getInitialPagination();
    const urlFilters = getInitialFilters();
    
    setPagination(urlPagination);
    setFilters(urlFilters);
    
    // Fetch projects with URL parameters
    fetchProjects(
      urlPagination.current,
      urlPagination.pageSize,
      urlFilters.search,
      urlFilters.status,
      urlFilters.sortBy,
      urlFilters.sortOrder,
      true
    );
  }, [searchParams]);

  // Load projects on component mount
  useEffect(() => {
    if (!initialLoading) return; // Prevent double loading
    
    fetchProjects(
      pagination.current,
      pagination.pageSize,
      filters.search,
      filters.status,
      filters.sortBy,
      filters.sortOrder,
      true
    );
  }, []);

  // Handle table changes (pagination, sorting)
  const handleTableChange = (paginationInfo: any, filtersInfo: any, sorterInfo: any) => {
    let newSortBy = filters.sortBy;
    let newSortOrder = filters.sortOrder;
    
    // Handle sorting
    if (sorterInfo && sorterInfo.field && sorterInfo.order) {
      newSortBy = sorterInfo.field;
      newSortOrder = sorterInfo.order === 'ascend' ? 'asc' : 'desc';
    } else if (sorterInfo && sorterInfo.field && !sorterInfo.order) {
      // Clear sorting - reset to default
      newSortBy = 'created_at';
      newSortOrder = 'desc';
    }
    
    const newPagination = {
      current: paginationInfo.current,
      pageSize: paginationInfo.pageSize,
      total: pagination.total
    };
    
    const newFilters = {
      ...filters,
      sortBy: newSortBy,
      sortOrder: newSortOrder
    };
    
    // Update state
    setPagination(newPagination);
    setFilters(newFilters);
    
    // Update URL parameters
    updateUrlParams(newPagination, newFilters);
    
    // Fetch projects with new parameters
    fetchProjects(
      paginationInfo.current, 
      paginationInfo.pageSize,
      filters.search,
      filters.status,
      newSortBy,
      newSortOrder
    );
  };

  // Handle search input change with debouncing
  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const searchValue = e.target.value;
    const newFilters = { ...filters, search: searchValue };
    const newPagination = { ...pagination, current: 1 }; // Reset to first page
    
    setFilters(newFilters);
    setPagination(newPagination);
    
    // Update URL parameters
    updateUrlParams(newPagination, newFilters);
    
    // Reset to first page when searching
    fetchProjects(1, pagination.pageSize, searchValue, filters.status, filters.sortBy, filters.sortOrder);
  };

  // Handle status filter change
  const handleStatusChange = (statusValue: 'all' | 'active' | 'draft' | 'archived') => {
    const newFilters = { ...filters, status: statusValue };
    const newPagination = { ...pagination, current: 1 }; // Reset to first page
    
    setFilters(newFilters);
    setPagination(newPagination);
    
    // Update URL parameters
    updateUrlParams(newPagination, newFilters);
    
    // Reset to first page when filtering
    fetchProjects(1, pagination.pageSize, filters.search, statusValue, filters.sortBy, filters.sortOrder);
  };

  // Clear all filters
  const handleClearFilters = () => {
    const resetFilters = {
      search: '',
      status: 'all' as const,
      sortBy: 'created_at' as const,
      sortOrder: 'desc' as const
    };
    const resetPagination = { ...pagination, current: 1 };
    
    setFilters(resetFilters);
    setPagination(resetPagination);
    
    // Clear URL parameters
    setSearchParams(new URLSearchParams());
    
    fetchProjects(1, pagination.pageSize, '', 'all', 'created_at', 'desc');
  };

  // Handle create project
  const handleCreateProject = async (formData: CreateProjectFormData | EditProjectFormData) => {
    try {
      // Reset form errors
      setErrorStates(prev => ({ ...prev, form: null }));
      setLoadingStates(prev => ({ ...prev, form: true }));
      
      const response = await projectsService.createProject(formData as CreateProjectFormData);
      
      if (response.data) {
        notification.success({
          message: 'Success',
          description: 'Project created successfully',
          duration: 3,
        });
        setDrawers(prev => ({ ...prev, create: false }));
        // Refresh the projects list
        fetchProjects(1, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder);
      } else {
        throw new Error('Failed to create project');
      }
    } catch (error: any) {
      const { errorMessage, errorType } = handleApiError(error, 'create', false);
      
      // Set form error state
      setErrorStates(prev => ({ ...prev, form: errorMessage }));
      
      // Show specific error notification
      if (error?.response?.status === 422) {
        // Validation errors - show field-specific messages
        notification.warning({
          message: 'Validation Error',
          description: errorMessage,
          duration: 5,
        });
      } else {
        notification[errorType]({
          message: 'Create Failed',
          description: errorMessage,
          duration: 5,
        });
      }
      
      throw error; // Re-throw to prevent form from closing
    } finally {
      setLoadingStates(prev => ({ ...prev, form: false }));
    }
  };

  // Handle edit project
  const handleEditProject = async (formData: CreateProjectFormData | EditProjectFormData) => {
    if (!selectedProject) {
      notification.error({
        message: 'Error',
        description: 'No project selected for editing',
        duration: 3,
      });
      return;
    }

    try {
      // Reset form errors
      setErrorStates(prev => ({ ...prev, form: null }));
      setLoadingStates(prev => ({ ...prev, form: true }));
      
      const response = await projectsService.updateProject(selectedProject.id, formData as EditProjectFormData);
      
      if (response.data) {
        notification.success({
          message: 'Success',
          description: 'Project updated successfully',
          duration: 3,
        });
        setDrawers(prev => ({ ...prev, edit: false }));
        setSelectedProject(null);
        // Refresh the projects list
        fetchProjects(pagination.current, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder);
      } else {
        throw new Error('Failed to update project');
      }
    } catch (error: any) {
      const { errorMessage, errorType } = handleApiError(error, 'update', false);
      
      // Set form error state
      setErrorStates(prev => ({ ...prev, form: errorMessage }));
      
      // Handle specific error cases
      if (error?.response?.status === 404) {
        notification.warning({
          message: 'Project Not Found',
          description: 'This project may have been deleted by another user. Refreshing the list...',
          duration: 5,
        });
        // Refresh the list and close the drawer
        fetchProjects(pagination.current, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder);
        setDrawers(prev => ({ ...prev, edit: false }));
        setSelectedProject(null);
        return; // Don't re-throw in this case
      } else if (error?.response?.status === 422) {
        notification.warning({
          message: 'Validation Error',
          description: errorMessage,
          duration: 5,
        });
      } else {
        notification[errorType]({
          message: 'Update Failed',
          description: errorMessage,
          duration: 5,
        });
      }
      
      throw error; // Re-throw to prevent form from closing
    } finally {
      setLoadingStates(prev => ({ ...prev, form: false }));
    }
  };

  // Handle delete project
  const handleDeleteProject = async (project: Project) => {
    ConfirmDialog.delete({
      title: 'Delete Project',
      content: `Are you sure you want to delete the project "${project.name}"? This action will archive the project and it can be restored later if needed. All associated user stories and test cases will be preserved.`,
      cancelText: 'Cancel',
      onConfirm: async () => {
        try {
          // Add project ID to delete loading set
          setLoadingStates(prev => {
            const newDeleteSet = new Set(prev.delete);
            newDeleteSet.add(project.id);
            return { ...prev, delete: newDeleteSet };
          });

          const response = await projectsService.deleteProject(project.id);
          
          if (response.data !== undefined) {
            notification.success({
              message: 'Success',
              description: `Project "${project.name}" has been deleted successfully`,
              duration: 4,
            });
            // Refresh the projects list
            fetchProjects(pagination.current, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder);
          } else {
            throw new Error('Failed to delete project');
          }
        } catch (error: any) {
          const { errorMessage, errorType } = handleApiError(error, 'delete', false);
          
          // Handle specific error cases
          if (error?.response?.status === 404) {
            notification.info({
              message: 'Project Already Deleted',
              description: 'This project has already been deleted. Refreshing the list...',
              duration: 4,
            });
            // Refresh the list
            fetchProjects(pagination.current, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder);
          } else if (error?.response?.status === 403) {
            notification.warning({
              message: 'Permission Denied',
              description: 'You don\'t have permission to delete this project. Contact your administrator.',
              duration: 5,
            });
          } else {
            notification[errorType]({
              message: 'Delete Failed',
              description: `Failed to delete "${project.name}": ${errorMessage}`,
              duration: 5,
            });
          }
        } finally {
          // Remove project ID from delete loading set
          setLoadingStates(prev => {
            const newDeleteSet = new Set(prev.delete);
            newDeleteSet.delete(project.id);
            return { ...prev, delete: newDeleteSet };
          });
        }
      }
    });
  };

  // Handle drawer open/close with loading states
  const handleOpenCreateDrawer = () => {
    setLoadingStates(prev => ({ ...prev, drawer: { ...prev.drawer, create: true } }));
    setDrawers(prev => ({ ...prev, create: true }));
    // Simulate drawer loading time
    setTimeout(() => {
      setLoadingStates(prev => ({ ...prev, drawer: { ...prev.drawer, create: false } }));
    }, 300);
  };

  const handleCloseCreateDrawer = () => {
    setDrawers(prev => ({ ...prev, create: false }));
    setLoadingStates(prev => ({ ...prev, drawer: { ...prev.drawer, create: false } }));
    setErrorStates(prev => ({ ...prev, form: null }));
  };

  const handleOpenEditDrawer = (project: Project) => {
    setLoadingStates(prev => ({ ...prev, drawer: { ...prev.drawer, edit: true } }));
    setSelectedProject(project);
    setDrawers(prev => ({ ...prev, edit: true }));
    setErrorStates(prev => ({ ...prev, form: null }));
    // Simulate drawer loading time
    setTimeout(() => {
      setLoadingStates(prev => ({ ...prev, drawer: { ...prev.drawer, edit: false } }));
    }, 300);
  };

  const handleCloseEditDrawer = () => {
    setDrawers(prev => ({ ...prev, edit: false }));
    setSelectedProject(null);
    setLoadingStates(prev => ({ ...prev, drawer: { ...prev.drawer, edit: false } }));
    setErrorStates(prev => ({ ...prev, form: null }));
  };

  // Cleanup debounced searches on unmount
  useEffect(() => {
    return () => {
      projectsService.cancelPendingSearches();
    };
  }, []);

  // Get role-based messaging and permissions
  const getRoleBasedInfo = () => {
    const userRole = currentUser?.role;
    
    switch (userRole) {
      case 'viewer':
        return {
          subtitle: 'View project summaries and details (read-only access)',
          showAlert: true,
          alertMessage: 'You have read-only access to project summaries. Contact your project manager for full project access.',
          alertType: 'info' as const,
          canCreate: false,
          canEdit: false,
          canDelete: false,
          canView: true
        };
      case 'qa_engineer':
        return {
          subtitle: 'View project information and details (read-only access)',
          showAlert: true,
          alertMessage: 'You have read-only access to projects. Contact your project manager to create or modify projects.',
          alertType: 'info' as const,
          canCreate: false,
          canEdit: false,
          canDelete: false,
          canView: true
        };
      case 'project_manager':
        return {
          subtitle: 'Manage your QA projects and view project overviews',
          showAlert: false,
          alertMessage: '',
          alertType: 'info' as const,
          canCreate: true,
          canEdit: true,
          canDelete: false,
          canView: true
        };
      case 'tenant_admin':
      case 'super_admin':
        return {
          subtitle: 'Manage your QA projects and view project overviews',
          showAlert: false,
          alertMessage: '',
          alertType: 'info' as const,
          canCreate: true,
          canEdit: true,
          canDelete: true,
          canView: true
        };
      default:
        return {
          subtitle: 'Manage your QA projects and view project overviews',
          showAlert: false,
          alertMessage: '',
          alertType: 'info' as const,
          canCreate: false,
          canEdit: false,
          canDelete: false,
          canView: true
        };
    }
  };

  const roleInfo = getRoleBasedInfo();

  const columns = [
    {
      title: 'Project Name',
      dataIndex: 'name',
      key: 'name',
      sorter: true,
      sortOrder: filters.sortBy === 'name' ? (filters.sortOrder === 'asc' ? 'ascend' : 'descend') as SortOrder : undefined,
      render: (text: string) => <strong>{text}</strong>
    },
    {
      title: 'Description',
      dataIndex: 'description',
      key: 'description',
      ellipsis: true,
      render: (text: string) => text || <span style={{ color: '#999', fontStyle: 'italic' }}>No description</span>
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const colorMap = {
          active: 'green',
          draft: 'orange',
          archived: 'red'
        };
        return (
          <Tag color={colorMap[status as keyof typeof colorMap] || 'default'}>
            {status.toUpperCase()}
          </Tag>
        );
      }
    },
    {
      title: 'Priority',
      dataIndex: 'priority',
      key: 'priority',
      sorter: true,
      sortOrder: filters.sortBy === 'priority' ? (filters.sortOrder === 'asc' ? 'ascend' : 'descend') as SortOrder : undefined,
      render: (priority: string) => {
        const colorMap = {
          low: 'blue',
          medium: 'orange',
          high: 'red',
          critical: 'purple'
        };
        return (
          <Tag color={colorMap[priority as keyof typeof colorMap] || 'default'}>
            {priority.toUpperCase()}
          </Tag>
        );
      }
    },
    {
      title: 'Stories',
      dataIndex: 'total_stories',
      key: 'total_stories',
      render: (count: number) => count || 0
    },
    {
      title: 'Test Cases',
      dataIndex: 'total_test_cases',
      key: 'total_test_cases',
      render: (count: number) => count || 0
    },
    {
      title: 'Team Size',
      dataIndex: 'team_size',
      key: 'team_size',
      render: (size: number) => size || 0
    },
    {
      title: 'Created',
      dataIndex: 'created_at',
      key: 'created_at',
      sorter: true,
      sortOrder: filters.sortBy === 'created_at' ? (filters.sortOrder === 'asc' ? 'ascend' : 'descend') as SortOrder : undefined,
      render: (date: string) => new Date(date).toLocaleDateString()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: any) => (
        <Space size="middle">
          {roleInfo.canView && (
            <Button 
              type="link" 
              icon={<EyeOutlined />}
              onClick={() => console.log('View project:', record.id)}
            >
              View
            </Button>
          )}
          {roleInfo.canEdit ? (
            <Button 
              type="link" 
              icon={<EditOutlined />}
              onClick={() => handleOpenEditDrawer(record)}
              loading={loadingStates.drawer.edit && selectedProject?.id === record.id}
            >
              Edit
            </Button>
          ) : roleInfo.canView && (
            <Tooltip title="You don't have permission to edit projects. Contact your administrator for access.">
              <Button 
                type="link" 
                icon={<EditOutlined />}
                disabled
              >
                Edit
              </Button>
            </Tooltip>
          )}
          {roleInfo.canDelete ? (
            <Button 
              type="link" 
              icon={<DeleteOutlined />}
              danger
              onClick={() => handleDeleteProject(record)}
              loading={loadingStates.delete.has(record.id)}
            >
              Delete
            </Button>
          ) : roleInfo.canView && (
            <Tooltip title="You don't have permission to delete projects. Contact your administrator for access.">
              <Button 
                type="link" 
                icon={<DeleteOutlined />}
                disabled
                danger
              >
                Delete
              </Button>
            </Tooltip>
          )}
        </Space>
      )
    }
  ];

  return (
    <PageContainer
      title="Projects"
      subTitle={roleInfo.subtitle}
      extra={
        roleInfo.canCreate ? [
          <Button 
            key="create" 
            type="primary" 
            icon={<PlusOutlined />}
            onClick={handleOpenCreateDrawer}
          >
            New Project
          </Button>
        ] : []
      }
    >
      {roleInfo.showAlert && (
        <Alert
          message={roleInfo.alertMessage}
          type={roleInfo.alertType}
          showIcon
          icon={<InfoCircleOutlined />}
          style={{ marginBottom: 16 }}
          closable
        />
      )}
      
      {/* Network Error Banner */}
      {errorStates.network && (
        <Alert
          message="Connection Issues"
          description="Having trouble connecting to the server. Some features may not work properly."
          type="warning"
          showIcon
          icon={<ExclamationCircleOutlined />}
          style={{ marginBottom: 16 }}
          action={
            <Button 
              size="small" 
              type="primary" 
              onClick={() => handleRetry('fetch')}
              icon={<ReloadOutlined />}
            >
              Retry
            </Button>
          }
          closable
          onClose={() => setErrorStates(prev => ({ ...prev, network: false }))}
        />
      )}
      
      {/* Fetch Error Banner */}
      {errorStates.fetch && !errorStates.network && (
        <Alert
          message="Failed to Load Projects"
          description={errorStates.fetch}
          type="error"
          showIcon
          style={{ marginBottom: 16 }}
          action={
            <Button 
              size="small" 
              type="primary" 
              onClick={() => handleRetry('fetch')}
              icon={<ReloadOutlined />}
            >
              Retry
            </Button>
          }
          closable
          onClose={() => setErrorStates(prev => ({ ...prev, fetch: null }))}
        />
      )}
      <Card>
        {/* Search and Filter Controls */}
        <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
          <Col xs={24} sm={12} md={8}>
            <Input
              placeholder="Search projects by name or description..."
              prefix={<SearchOutlined />}
              value={filters.search}
              onChange={handleSearchChange}
              allowClear
              style={{ width: '100%' }}
            />
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Select
              placeholder="Filter by status"
              value={filters.status}
              onChange={handleStatusChange}
              style={{ width: '100%' }}
              options={[
                { label: 'All Status', value: 'all' },
                { label: 'Active', value: 'active' },
                { label: 'Draft', value: 'draft' },
                { label: 'Archived', value: 'archived' }
              ]}
            />
          </Col>
          <Col xs={24} sm={24} md={10}>
            <Space>
              <Button onClick={handleClearFilters}>
                Clear Filters
              </Button>
              <span style={{ color: '#666', fontSize: '14px' }}>
                {loading ? 'Loading...' : `${pagination.total} project${pagination.total !== 1 ? 's' : ''} found`}
              </span>
            </Space>
          </Col>
        </Row>

        {/* Projects Table */}
        {initialLoading ? (
          <div>
            <Skeleton active paragraph={{ rows: 2 }} style={{ marginBottom: 16 }} />
            <Skeleton active paragraph={{ rows: 8 }} />
          </div>
        ) : (
          <Spin spinning={loadingStates.table}>
            <Table
              columns={columns}
              dataSource={projects}
              rowKey="id"
              pagination={{
                ...pagination,
                showSizeChanger: true,
                showQuickJumper: true,
                showTotal: (total, range) => 
                  `${range[0]}-${range[1]} of ${total} projects`,
                pageSizeOptions: ['10', '20', '50', '100'],
                size: 'default',
                position: ['bottomCenter'],
                hideOnSinglePage: false,
                responsive: true
              }}
              onChange={handleTableChange}
              scroll={{ x: 'max-content' }}
              locale={{
                emptyText: (
                  <Empty
                    image={Empty.PRESENTED_IMAGE_SIMPLE}
                    description={
                      filters.search || filters.status !== 'all' 
                        ? 'No projects match your search criteria'
                        : 'No projects found. Create your first project to get started.'
                    }
                  />
                )
              }}
            />
          </Spin>
        )}
      </Card>

      {/* Create Project Drawer */}
      <Drawer
        title="Create New Project"
        width={600}
        open={drawers.create}
        onClose={handleCloseCreateDrawer}
        destroyOnClose
        styles={{
          body: {
            paddingBottom: 80,
          },
        }}
      >
        {loadingStates.drawer.create ? (
          <LoadingSpinner tip="Loading form..." />
        ) : (
          <>
            {errorStates.form && (
              <Alert
                message="Form Error"
                description={errorStates.form}
                type="error"
                showIcon
                style={{ marginBottom: 16 }}
                closable
                onClose={() => setErrorStates(prev => ({ ...prev, form: null }))}
              />
            )}
            <ProjectForm
              mode="create"
              onSubmit={handleCreateProject}
              onCancel={handleCloseCreateDrawer}
              loading={loadingStates.form}
            />
          </>
        )}
      </Drawer>

      {/* Edit Project Drawer */}
      <Drawer
        title="Edit Project"
        width={600}
        open={drawers.edit}
        onClose={handleCloseEditDrawer}
        destroyOnClose
        styles={{
          body: {
            paddingBottom: 80,
          },
        }}
      >
        {loadingStates.drawer.edit ? (
          <LoadingSpinner tip="Loading project data..." />
        ) : selectedProject ? (
          <>
            {errorStates.form && (
              <Alert
                message="Form Error"
                description={errorStates.form}
                type="error"
                showIcon
                style={{ marginBottom: 16 }}
                closable
                onClose={() => setErrorStates(prev => ({ ...prev, form: null }))}
              />
            )}
            <ProjectForm
              mode="edit"
              initialValues={selectedProject}
              onSubmit={handleEditProject}
              onCancel={handleCloseEditDrawer}
              loading={loadingStates.form}
            />
          </>
        ) : null}
      </Drawer>
    </PageContainer>
  );
};

// Main component with role-based access control
const ProjectsListPage: React.FC = () => {
  return (
    <RequireRole
      allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}
      showUnauthorized={true}
    >
      <ProjectsListPageContent />
    </RequireRole>
  );
};

export default ProjectsListPage;