import React, { useState, useEffect, useCallback } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { Card, Button, Table, Space, Tag, message, Spin, Input, Select, Row, Col, Empty, Drawer } from 'antd';
import { PlusOutlined, EyeOutlined, EditOutlined, SearchOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import { projectsService, Project, GetProjectsParams } from '../../services/projects';
import ProjectForm, { CreateProjectFormData } from '../../components/projects/ProjectForm';

const ProjectsListPage: React.FC = () => {
  const { currentUser, hasAnyRole } = useAuth();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({
    current: 1,
    pageSize: 10,
    total: 0
  });
  
  // Filter state
  const [filters, setFilters] = useState<{
    search: string;
    status: 'all' | 'active' | 'draft' | 'archived';
    sortBy: 'name' | 'created_at' | 'updated_at' | 'priority';
    sortOrder: 'asc' | 'desc';
  }>({
    search: '',
    status: 'all',
    sortBy: 'created_at',
    sortOrder: 'desc'
  });

  // Drawer state
  const [drawers, setDrawers] = useState({
    create: false,
    edit: false
  });
  
  // Form loading state
  const [formLoading, setFormLoading] = useState(false);

  // Fetch projects from API with filters
  const fetchProjects = useCallback(async (
    page = pagination.current, 
    limit = pagination.pageSize,
    searchTerm = filters.search,
    statusFilter = filters.status,
    sortBy = filters.sortBy,
    sortOrder = filters.sortOrder
  ) => {
    try {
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
        setProjects(response.data.projects);
        setPagination({
          current: page,
          pageSize: limit,
          total: response.data.total
        });
      }
    } catch (error) {
      console.error('Error fetching projects:', error);
      message.error('Failed to load projects');
      // Set empty state on error
      setProjects([]);
      setPagination(prev => ({ ...prev, total: 0 }));
    } finally {
      setLoading(false);
    }
  }, [pagination.current, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder]);

  // Load projects on component mount and when filters change
  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

  // Handle pagination change
  const handleTableChange = (paginationInfo: any, filtersInfo: any, sorterInfo: any) => {
    let newSortBy = filters.sortBy;
    let newSortOrder = filters.sortOrder;
    
    // Handle sorting
    if (sorterInfo && sorterInfo.field && sorterInfo.order) {
      newSortBy = sorterInfo.field;
      newSortOrder = sorterInfo.order === 'ascend' ? 'asc' : 'desc';
      
      // Update filters state
      setFilters(prev => ({
        ...prev,
        sortBy: newSortBy,
        sortOrder: newSortOrder
      }));
    }
    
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
    setFilters(prev => ({ ...prev, search: searchValue }));
    
    // Reset to first page when searching
    fetchProjects(1, pagination.pageSize, searchValue, filters.status, filters.sortBy, filters.sortOrder);
  };

  // Handle status filter change
  const handleStatusChange = (statusValue: 'all' | 'active' | 'draft' | 'archived') => {
    setFilters(prev => ({ ...prev, status: statusValue }));
    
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
    
    setFilters(resetFilters);
    fetchProjects(1, pagination.pageSize, '', 'all', 'created_at', 'desc');
  };

  // Handle create project
  const handleCreateProject = async (formData: CreateProjectFormData) => {
    try {
      setFormLoading(true);
      const response = await projectsService.createProject(formData);
      
      if (response.success) {
        message.success('Project created successfully');
        setDrawers(prev => ({ ...prev, create: false }));
        // Refresh the projects list
        fetchProjects(1, pagination.pageSize, filters.search, filters.status, filters.sortBy, filters.sortOrder);
      } else {
        throw new Error(response.message || 'Failed to create project');
      }
    } catch (error: any) {
      console.error('Error creating project:', error);
      message.error(error.message || 'Failed to create project. Please try again.');
      throw error; // Re-throw to prevent form from closing
    } finally {
      setFormLoading(false);
    }
  };

  // Handle drawer open/close
  const handleOpenCreateDrawer = () => {
    setDrawers(prev => ({ ...prev, create: true }));
  };

  const handleCloseCreateDrawer = () => {
    setDrawers(prev => ({ ...prev, create: false }));
  };

  // Cleanup debounced searches on unmount
  useEffect(() => {
    return () => {
      projectsService.cancelPendingSearches();
    };
  }, []);

  const columns = [
    {
      title: 'Project Name',
      dataIndex: 'name',
      key: 'name',
      sorter: true,
      sortOrder: filters.sortBy === 'name' ? (filters.sortOrder === 'asc' ? 'ascend' : 'descend') : null,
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
      sortOrder: filters.sortBy === 'priority' ? (filters.sortOrder === 'asc' ? 'ascend' : 'descend') : null,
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
      sortOrder: filters.sortBy === 'created_at' ? (filters.sortOrder === 'asc' ? 'ascend' : 'descend') : null,
      render: (date: string) => new Date(date).toLocaleDateString()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_: any, record: any) => (
        <Space size="middle">
          <Button 
            type="link" 
            icon={<EyeOutlined />}
            onClick={() => console.log('View project:', record.id)}
          >
            View
          </Button>
          {hasAnyRole(['project_manager', 'tenant_admin', 'super_admin']) && (
            <Button 
              type="link" 
              icon={<EditOutlined />}
              onClick={() => console.log('Edit project:', record.id)}
            >
              Edit
            </Button>
          )}
        </Space>
      )
    }
  ];

  return (
    <PageContainer
      title="Projects"
      subTitle="Manage your QA projects and view project overviews"
      extra={
        hasAnyRole(['project_manager', 'tenant_admin', 'super_admin']) ? [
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
        <Spin spinning={loading}>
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
              pageSizeOptions: ['10', '20', '50', '100']
            }}
            onChange={handleTableChange}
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
        <ProjectForm
          mode="create"
          onSubmit={handleCreateProject}
          onCancel={handleCloseCreateDrawer}
          loading={formLoading}
        />
      </Drawer>
    </PageContainer>
  );
};

export default ProjectsListPage;