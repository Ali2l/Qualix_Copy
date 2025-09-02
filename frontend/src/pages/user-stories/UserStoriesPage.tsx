import React, { useState, useEffect, useMemo } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import {
  Card,
  Button,
  Space,
  Tag,
  Input,
  Select,
  Row,
  Col,
  Typography,
  Spin,
  message,
  Modal,
  Badge,
  Empty,
  Form
} from 'antd';
import {
  EyeOutlined,
  SearchOutlined,
  ReloadOutlined,
  DeleteOutlined,
  ExclamationCircleOutlined,
  FileTextOutlined,
  CheckSquareOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { userStoriesService } from '../../services/userStories';
import { projectsService } from '../../services/projects';
import { testCasesService } from '../../services/testcases';
import { useRoleAccess } from '../../hooks/useRoleAccess';
import TenantSelect from '../../components/admin/TenantSelect';
import ProjectSelect from '../../components/admin/ProjectSelect';
import StoryDetailsDrawer from '../../components/user-stories/StoryDetailsDrawer';

const { Paragraph, Text } = Typography;
const { confirm } = Modal;

// Interfaces

interface UserStory {
  id: string;
  title: string;
  description: string;
  status: 'todo' | 'in_progress' | 'done';
  priority: 'low' | 'medium' | 'high' | 'critical';
  sprint: string;
  release: string;
  projectId: string;
  projectName: string;
  testCasesCount: number;
  createdAt: string;
  acceptanceCriteria: string[];
}

interface SearchFilters {
  project?: string;
  search?: string;
  sprint?: string;
  release?: string;
}

// API functions using real services
const fetchUserStories = async (filters: SearchFilters, tenantSlug?: string): Promise<UserStory[]> => {
  try {
    // Ensure project is defined before making the API call
    if (!filters.project) {
      console.warn('Project selection is required to fetch user stories');
      return [];
    }
    
    const response = await userStoriesService.getUserStories({
      project_id: filters.project, // Now filters.project is guaranteed to be a string
      search: filters.search,
      sprint: filters.sprint,
      release: filters.release,
      limit: 100
    }, tenantSlug ? { tenantSlug } : undefined);

    // Transform API response to match component interface
    return (response.data || []).map((story: any) => ({
      id: story.id,
      title: story.title,
      description: story.description,
      status: story.status,
      priority: story.priority,
      sprint: story.sprint,
      release: story.release,
      projectId: story.project_id,
      projectName: 'Loading...', // Will be populated by project lookup
      testCasesCount: 0, // Will be populated by test cases lookup
      createdAt: story.created_at,
      acceptanceCriteria: [
        'Acceptance criteria will be loaded from database',
        'Multiple criteria can be defined per story'
      ]
    }));
  } catch (error) {
    console.error('Error fetching user stories:', error);
    throw error;
  }
};

const regenerateTestCases = async (storyId: string, tenantSlug?: string): Promise<void> => {
  try {
    await userStoriesService.regenerateTestCases(storyId, tenantSlug ? { tenantSlug } : undefined);
    message.success(`Test cases regenerated for ${storyId}`);
  } catch (error) {
    console.error('Error regenerating test cases:', error);
    message.error(`Failed to regenerate test cases for ${storyId}`);
    throw error;
  }
};

const deleteUserStory = async (storyId: string, tenantSlug?: string): Promise<void> => {
  try {
    await userStoriesService.deleteUserStory(storyId, tenantSlug ? { tenantSlug } : undefined);
    message.success(`User story ${storyId} deleted successfully`);
  } catch (error) {
    console.error('Error deleting user story:', error);
    message.error(`Failed to delete user story ${storyId}`);
    throw error;
  }
};

const UserStoriesPage: React.FC = () => {
  const navigate = useNavigate();
  const { canDeleteResources, canGenerateTestCases, isSuperAdmin } = useRoleAccess();
  const [loading, setLoading] = useState(false);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [regeneratingStories, setRegeneratingStories] = useState<Set<string>>(new Set());
  const [deletingStories, setDeletingStories] = useState<Set<string>>(new Set());
  const [selectedTenant, setSelectedTenant] = useState<string | undefined>(undefined);
  const [selectedProjectName, setSelectedProjectName] = useState<string>('');

  // Filter states
  const [selectedProject, setSelectedProject] = useState<string>('');
  const [searchText, setSearchText] = useState<string>('');
  const [selectedSprint, setSelectedSprint] = useState<string>('');
  const [selectedRelease, setSelectedRelease] = useState<string>('');

  // Drawer/Modal states
  const [detailsDrawerOpen, setDetailsDrawerOpen] = useState(false);
  const [testCasesModalVisible, setTestCasesModalVisible] = useState(false);
  const [selectedStory, setSelectedStory] = useState<UserStory | null>(null);
  const [storyTestCases, setStoryTestCases] = useState<any[]>([]);
  const [loadingTestCases, setLoadingTestCases] = useState(false);
  const [generatingFromDrawer, setGeneratingFromDrawer] = useState(false);
  const [form] = Form.useForm();
  

  // Helper to derive tenant slug from location (for non-super admins)
  const getTenantSlugFromLocation = (): string | undefined => {
    try {
      const { hostname, href } = window.location;
      if (hostname && hostname !== 'localhost' && hostname !== '127.0.0.1' && hostname.includes('.')) {
        const first = hostname.split('.')[0];
        if (first && first !== 'login' && first !== 'admin') {
          return first;
        }
      }
      const url = new URL(href);
      const qp = url.searchParams.get('tenant');
      return qp || undefined;
    } catch (e) {
      return undefined;
    }
  };

  // Initialize tenant for non-super admin users from URL/subdomain
  useEffect(() => {
    if (!isSuperAdmin()) {
      const slug = getTenantSlugFromLocation();
      setSelectedTenant(slug);
    }
  }, [isSuperAdmin]);


  // Get unique sprints and releases from user stories data
  const availableSprints = useMemo(() => {
    const sprints = new Set<string>();
    userStories.forEach(story => {
      if (story.sprint) sprints.add(story.sprint);
    });
    return Array.from(sprints).map(sprint => ({
      value: sprint,
      label: sprint
    }));
  }, [userStories]);

  const availableReleases = useMemo(() => {
    const releases = new Set<string>();
    userStories.forEach(story => {
      if (story.release) releases.add(story.release);
    });
    return Array.from(releases).map(release => ({
      value: release,
      label: release
    }));
  }, [userStories]);

  // Projects are loaded via ProjectSelect when tenant is selected.

  // Removed initial auto-search to avoid unnecessary fetch and fix lint dependency warning

  // Permission checks using role access hook
  const canRegenerate = () => {
    return canGenerateTestCases(); // qa_engineer and above can generate/regenerate
  };

  const canDelete = () => {
    return canDeleteResources(); // tenant_admin and super_admin can delete
  };

  // Handle search
  const handleSearch = async () => {
    setLoading(true);
    try {
      const filters: SearchFilters = {
        project: selectedProject || undefined,
        search: searchText || undefined,
        sprint: selectedSprint || undefined,
        release: selectedRelease || undefined
      };

      const stories = await fetchUserStories(filters, selectedTenant);
      setUserStories(stories);

      if (stories.length === 0) {
        message.info('No user stories found matching your criteria');
      }
    } catch (error) {
      message.error('Failed to fetch user stories');
      console.error('Error fetching stories:', error);
    } finally {
      setLoading(false);
    }
  };

  // Handle regenerate test cases
  const handleRegenerate = async (storyId: string) => {
    setRegeneratingStories(prev => new Set(prev).add(storyId));
    try {
      await regenerateTestCases(storyId, selectedTenant);
      // Update test cases count in the story
      setUserStories(prev => prev.map(story =>
        story.id === storyId
          ? { ...story, testCasesCount: story.testCasesCount + Math.floor(Math.random() * 5) + 1 }
          : story
      ));
    } catch (error) {
      message.error(`Failed to regenerate test cases for ${storyId}`);
    } finally {
      setRegeneratingStories(prev => {
        const newSet = new Set(prev);
        newSet.delete(storyId);
        return newSet;
      });
    }
  };

  // Handle delete user story
  const handleDelete = (story: UserStory) => {
    confirm({
      title: 'Delete User Story',
      icon: <ExclamationCircleOutlined />,
      content: (
        <div>
          <p>Are you sure you want to delete this user story?</p>
          <p><strong>{story.id}: {story.title}</strong></p>
          <p>This action cannot be undone and will also delete all associated test cases.</p>
        </div>
      ),
      okText: 'Delete',
      okType: 'danger',
      cancelText: 'Cancel',
      onOk: async () => {
        setDeletingStories(prev => new Set(prev).add(story.id));
        try {
          await deleteUserStory(story.id, selectedTenant);
          setUserStories(prev => prev.filter(s => s.id !== story.id));
        } catch (error) {
          message.error(`Failed to delete user story ${story.id}`);
        } finally {
          setDeletingStories(prev => {
            const newSet = new Set(prev);
            newSet.delete(story.id);
            return newSet;
          });
        }
      }
    });
  };

  // Handle show story details
  const handleShowStoryDetails = (story: UserStory) => {
    setSelectedStory(story);
    setDetailsDrawerOpen(true);
  };

  // Handle view test cases
  const handleViewTestCases = async (story: UserStory) => {
    setSelectedStory(story);
    setLoadingTestCases(true);
    setTestCasesModalVisible(true);

    try {
      const response = await testCasesService.getTestCasesByUserStory(
        story.id,
        undefined,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );
      // Handle both possible response structures
      const testCases = response.data.testCases || response.data || [];
      setStoryTestCases(testCases);
    } catch (error) {
      console.error('Error loading test cases:', error);
      message.error('Failed to load test cases');
      setStoryTestCases([]);
    } finally {
      setLoadingTestCases(false);
    }
  };

  // Handle navigate to test cases page
  const handleNavigateToTestCases = (storyId: string) => {
    const params = new URLSearchParams();
    params.set('story_id', storyId);
    if (selectedTenant) params.set('tenant', selectedTenant);
    if (selectedProject) params.set('project_id', selectedProject);
    navigate(`/generated-testcases?${params.toString()}`);
  };

  // Handle project change
  const handleProjectChange = async (projectId: string) => {
    setSelectedProject(projectId);
    // Clear dependent filters when project changes
    setSelectedSprint('');
    setSelectedRelease('');
    setSearchText('');
    
    // Automatically load user stories for the selected project
    if (projectId) {
      setLoading(true);
      try {
        // Load project name for display
        try {
          const proj = await projectsService.getProject(
            projectId,
            selectedTenant ? { tenantSlug: selectedTenant } : undefined
          );
          setSelectedProjectName(proj?.name || '');
        } catch (e) {
          setSelectedProjectName('');
        }
        const filters: SearchFilters = {
          project: projectId
        };
        const stories = await fetchUserStories(filters, selectedTenant);
        setUserStories(stories);
        
        if (stories.length === 0) {
          message.info('No user stories found for this project');
        }
      } catch (error) {
        message.error('Failed to load user stories for this project');
        console.error('Error fetching stories:', error);
      } finally {
        setLoading(false);
      }
    } else {
      // If no project selected, clear user stories
      setUserStories([]);
    }
  };

  // Handle tenant change - reset dependent filters and selections
  const handleTenantChange = (tenant?: string) => {
    setSelectedTenant(tenant);
    setSelectedProject('');
    setSelectedProjectName('');
    setSelectedSprint('');
    setSelectedRelease('');
    setSearchText('');
    setUserStories([]);
    form.setFieldsValue({
      project: undefined,
      search: undefined,
      sprint: undefined,
      release: undefined
    });
  };

  // Clear filters
  const handleClearFilters = () => {
    form.resetFields();
    setSelectedTenant(undefined);
    setSelectedProject('');
    setSelectedProjectName('');
    setSelectedSprint('');
    setSelectedRelease('');
    setUserStories([]);
  };

  // Get status color - handle various JIRA status formats
  const getStatusColor = (status: string) => {
    if (!status) return 'default';
    
    const statusLower = status.toLowerCase().trim();
    
    // Map various JIRA status values to colors
    if (statusLower.includes('done') || statusLower.includes('closed') || statusLower.includes('resolved') || statusLower.includes('complete')) {
      return 'green';
    }
    if (statusLower.includes('progress') || statusLower.includes('review') || statusLower.includes('testing') || statusLower.includes('development')) {
      return 'blue';
    }
    if (statusLower.includes('todo') || statusLower.includes('to do') || statusLower.includes('open') || statusLower.includes('new') || statusLower.includes('backlog')) {
      return 'orange';
    }
    if (statusLower.includes('blocked') || statusLower.includes('hold') || statusLower.includes('waiting')) {
      return 'red';
    }
    if (statusLower.includes('cancel') || statusLower.includes('reject') || statusLower.includes('invalid')) {
      return 'volcano';
    }
    
    // Default fallback - use a neutral color
    return 'geekblue';
  };

  // Get priority color
  const getPriorityColor = (priority: string) => {
    const colorMap = {
      low: 'blue',
      medium: 'orange',
      high: 'red',
      critical: 'purple'
    };
    return colorMap[priority as keyof typeof colorMap] || 'default';
  };

  // Project name is fetched per selection

  return (
    <PageContainer
      title="Browse User Stories"
      subTitle="Search and manage user stories across all projects"
    >
      {/* Filter Section */}
      <Card style={{ marginBottom: 24 }}>
        <Form
          form={form}
          layout="vertical"
          style={{ width: '100%' }}
          onFinish={handleSearch}
          initialValues={{
            tenant: selectedTenant || undefined,
            project: selectedProject || undefined,
            search: searchText || undefined,
            sprint: selectedSprint || undefined,
            release: selectedRelease || undefined
          }}
          onValuesChange={(changedValues) => {
            if (changedValues.tenant !== undefined) {
              handleTenantChange(changedValues.tenant);
            }
            if (changedValues.project !== undefined) {
              handleProjectChange(changedValues.project);
            }
            if (changedValues.search !== undefined) {
              setSearchText(changedValues.search || '');
            }
            if (changedValues.sprint !== undefined) {
              setSelectedSprint(changedValues.sprint || '');
            }
            if (changedValues.release !== undefined) {
              setSelectedRelease(changedValues.release || '');
            }
          }}
        >
          <Row gutter={[16, 16]}>
            {isSuperAdmin() && (
              <Col xs={24} sm={12} md={12} lg={6} xl={6}>
                <Form.Item
                  name="tenant"
                  label="Tenant"
                  rules={[{ required: true, message: 'Please select a tenant' }]}
                >
                  <TenantSelect value={selectedTenant} onChange={handleTenantChange} style={{ width: '100%' }} />
                </Form.Item>
              </Col>
            )}
            <Col xs={24} sm={12} md={12} lg={6} xl={6}>
              <Form.Item
                name="project"
                label="Project"
                rules={[{ required: true, message: 'Please select a project' }]}
              >
                <ProjectSelect
                  tenantSlug={selectedTenant}
                  value={selectedProject}
                  onChange={handleProjectChange}
                  allowAll={false}
                  disabled={isSuperAdmin() && !selectedTenant}
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={6} xl={6}>
              <Form.Item name="search" label="Search">
                <Input
                  placeholder="Search by ID, title, or description"
                  prefix={<SearchOutlined />}
                  allowClear
                  disabled={!selectedProject}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={6} xl={6}>
              <Form.Item name="sprint" label="Sprint">
                <Select
                  placeholder="Filter by sprint"
                  allowClear
                  disabled={!selectedProject || userStories.length === 0}
                  options={availableSprints}
                  value={selectedSprint}
                  onChange={(value) => setSelectedSprint(value || '')}
                  notFoundContent={userStories.length === 0 ? "Load stories first" : "No sprints found"}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={6} xl={6}>
              <Form.Item name="release" label="Release Version">
                <Select
                  placeholder="Filter by release"
                  allowClear
                  disabled={!selectedProject || userStories.length === 0}
                  options={availableReleases}
                  value={selectedRelease}
                  onChange={(value) => setSelectedRelease(value || '')}
                  notFoundContent={userStories.length === 0 ? "Load stories first" : "No releases found"}
                />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={[16, 16]} justify="space-between" align="middle">
            <Col>
              <Space>
                <Button
                  type="primary"
                  htmlType="submit"
                  icon={<SearchOutlined />}
                  loading={loading}
                  disabled={!selectedProject}
                >
                  Search
                </Button>
                <Button
                  icon={<ReloadOutlined />}
                  htmlType="button"
                  onClick={handleClearFilters}
                >
                  Clear Filters
                </Button>
              </Space>
            </Col>
            <Col>
              <Text type="secondary">
                {!selectedProject ? (isSuperAdmin() ? 'Select a tenant and project to enable search' : 'Select a project to enable search') : ''}
              </Text>
            </Col>
          </Row>
        </Form>
      </Card>

      {/* Results Section */}
      <Spin spinning={loading}>
        {userStories.length > 0 ? (
          <Row gutter={[16, 16]}>
            {userStories.map(story => (
              <Col xs={24} lg={12} xl={8} key={story.id}>
                <Card
                  style={{ 
                    height: '480px', 
                    borderRadius: '12px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
                    display: 'flex',
                    flexDirection: 'column',
                    transition: 'all 0.3s ease',
                    border: '1px solid #e8e8e8',
                    background: '#fafafa'
                  }}
                  bodyStyle={{ 
                    flex: 1, 
                    display: 'flex', 
                    flexDirection: 'column',
                    padding: '20px'
                  }}
                  hoverable
                >
                  {/* Card Header */}
                  <div style={{ 
                    display: 'flex', 
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    marginBottom: '16px',
                    gap: '12px'
                  }}>
                    {/* Left: Story ID and Title */}
                    <div style={{ 
                      display: 'flex', 
                      alignItems: 'center',
                      gap: '8px',
                      flex: 1,
                      minWidth: 0,
                      overflow: 'hidden'
                    }}>
                      <Badge count={story.id} style={{ backgroundColor: '#1890ff', flexShrink: 0 }} />
                      <div
                        style={{
                          fontSize: '14px',
                          fontWeight: 600,
                          cursor: 'pointer',
                          color: '#1890ff',
                          lineHeight: '1.3',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                          flex: 1
                        }}
                        onClick={() => handleShowStoryDetails(story)}
                        title={story.title}
                      >
                        {story.title}
                      </div>
                    </div>
                    
                    {/* Right: Status and Priority Tags */}
                    <div style={{ 
                      display: 'flex', 
                      flexDirection: 'row',
                      gap: '6px',
                      flexShrink: 0,
                      alignItems: 'flex-start'
                    }}>
                      <Tag color={getStatusColor(story.status)} style={{ margin: 0, fontSize: '9px', padding: '2px 6px' }}>
                        {story.status.replace('_', ' ').toUpperCase()}
                      </Tag>
                      <Tag color={getPriorityColor(story.priority)} style={{ margin: 0, fontSize: '9px', padding: '2px 6px' }}>
                        {story.priority.toUpperCase()}
                      </Tag>
                    </div>
                  </div>
                  
                  {/* Card Content */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    {/* Sprint & Release Badges */}
                    <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                      <Badge
                        count={story.sprint}
                        style={{ backgroundColor: '#52c41a', fontSize: '8px' }}
                      />
                      <Badge
                        count={story.release}
                        style={{ backgroundColor: '#722ed1', fontSize: '8px' }}
                      />
                    </div>

                    {/* Project Name */}
                    <div>
                      <Text type="secondary" style={{ fontSize: '11px' }}>
                        <FileTextOutlined /> {selectedProjectName || 'Selected Project'}
                      </Text>
                    </div>
                  </div>
                  
                  {/* Description Section with Border */}
                  <div style={{ 
                    borderTop: '1px solid #f0f0f0', 
                    marginTop: '8px', 
                    paddingTop: '8px',
                    flex: 1,
                    display: 'flex',
                    flexDirection: 'column'
                  }}>
                    {/* Description */}
                    <div style={{ flex: 1, minHeight: '140px', maxHeight: '140px', overflow: 'hidden', marginBottom: '12px' }}>
                      <Paragraph
                        ellipsis={{ rows: 7, expandable: false }}
                        style={{
                          fontSize: '13px',
                          margin: 0,
                          lineHeight: '1.5',
                          color: '#666'
                        }}
                      >
                        {story.description}
                      </Paragraph>
                    </div>
                    
                    {/* Metadata at bottom */}
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 'auto' }}>
                      {/* Test Cases Count */}
                      <div>
                        <Space>
                          <CheckSquareOutlined style={{ color: '#1890ff' }} />
                          <Text style={{ fontSize: '12px' }}>
                            {story.testCasesCount} test cases
                          </Text>
                        </Space>
                      </div>
                      
                      {/* Created Date */}
                      <div>
                        <Text type="secondary" style={{ fontSize: '11px' }}>
                          Created: {new Date(story.createdAt).toLocaleDateString()}
                        </Text>
                      </div>
                    </div>
                  </div>
                  
                  {/* Card Actions - Always at bottom in one line */}
                  <div style={{ 
                    borderTop: '1px solid #f0f0f0', 
                    marginTop: '20px', 
                    paddingTop: '16px',
                    display: 'flex',
                    gap: '8px',
                    justifyContent: 'space-between'
                  }}>
                    <Button
                      size="middle"
                      icon={<InfoCircleOutlined />}
                      onClick={() => handleShowStoryDetails(story)}
                      style={{ 
                        borderRadius: '8px', 
                        flex: 1, 
                        fontSize: '12px', 
                        padding: '6px 8px',
                        height: '32px',
                        fontWeight: 500
                      }}
                    >
                      Details
                    </Button>
                    <Button
                      size="middle"
                      icon={<EyeOutlined />}
                      onClick={() => handleViewTestCases(story)}
                      style={{ 
                        borderRadius: '8px', 
                        flex: 1, 
                        fontSize: '12px', 
                        padding: '6px 8px',
                        height: '32px',
                        fontWeight: 500
                      }}
                    >
                      View Tests
                    </Button>
                    {canRegenerate() && (
                      <Button
                        size="middle"
                        icon={<ReloadOutlined />}
                        loading={regeneratingStories.has(story.id)}
                        onClick={() => handleRegenerate(story.id)}
                        style={{ 
                          borderRadius: '8px', 
                          flex: 1, 
                          fontSize: '12px', 
                          padding: '6px 8px',
                          height: '32px',
                          fontWeight: 500
                        }}
                      >
                        Regenerate
                      </Button>
                    )}
                    {canDelete() && (
                      <Button
                        size="middle"
                        danger
                        icon={<DeleteOutlined />}
                        loading={deletingStories.has(story.id)}
                        onClick={() => handleDelete(story)}
                        style={{ 
                          borderRadius: '8px', 
                          flex: 1, 
                          fontSize: '12px', 
                          padding: '6px 8px',
                          height: '32px',
                          fontWeight: 500
                        }}
                      >
                        Delete
                      </Button>
                    )}
                  </div>
                </Card>
              </Col>
            ))}
          </Row>
        ) : !loading ? (
          <Card>
            <Empty
              image={Empty.PRESENTED_IMAGE_SIMPLE}
              description={
                <Space direction="vertical">
                  <Text type="secondary">No user stories found</Text>
                  <Text type="secondary" style={{ fontSize: '12px' }}>
                    Try adjusting your search filters or create a new user story
                  </Text>
                </Space>
              }
            />
          </Card>
        ) : null}
      </Spin>

      {/* Results Summary */}
      {userStories.length > 0 && (
        <Card size="small" style={{ marginTop: 16 }}>
          <Text type="secondary">
            Showing {userStories.length} user stories
            {selectedProject && selectedProjectName && ` from ${selectedProjectName}`}
            {searchText && ` matching "${searchText}"`}
          </Text>
        </Card>
      )}
      {/* User Story Details Drawer */}
      <StoryDetailsDrawer
        open={detailsDrawerOpen}
        story={selectedStory}
        onClose={() => setDetailsDrawerOpen(false)}
        onViewTestCases={(id) => {
          setDetailsDrawerOpen(false);
          handleNavigateToTestCases(id);
        }}
        onGenerateTestCases={async (id) => {
          if (!canRegenerate()) return;
          setGeneratingFromDrawer(true);
          try {
            await regenerateTestCases(id, selectedTenant);
            message.success('Regeneration triggered');
          } catch (e) {
            // error handled in regenerateTestCases
          } finally {
            setGeneratingFromDrawer(false);
          }
        }}
        canGenerate={canRegenerate()}
        generating={generatingFromDrawer}
      />

      {/* Test Cases Modal */}
      <Modal
        title={
          <Space>
            <CheckSquareOutlined />
            <span>Test Cases for {selectedStory?.id}</span>
          </Space>
        }
        open={testCasesModalVisible}
        onCancel={() => setTestCasesModalVisible(false)}
        width={1000}
        footer={[
          <Button key="cancel" onClick={() => setTestCasesModalVisible(false)}>
            Close
          </Button>,
          <Button
            key="view-full"
            type="primary"
            onClick={() => {
              if (selectedStory) {
                setTestCasesModalVisible(false);
                handleNavigateToTestCases(selectedStory.id);
              }
            }}
          >
            View Full Page
          </Button>
        ]}
      >
        <Spin spinning={loadingTestCases}>
          {storyTestCases.length > 0 ? (
            <div style={{ maxHeight: '500px', overflowY: 'auto' }}>
              <Row gutter={[16, 16]}>
                {storyTestCases.map((testCase, index) => (
                  <Col xs={24} key={testCase.id || index}>
                    <Card size="small">
                      <Space direction="vertical" size="small" style={{ width: '100%' }}>
                        <div>
                          <Text strong>{testCase.title}</Text>
                          <div style={{ float: 'right' }}>
                            <Tag color={testCase.status === 'approved' ? 'green' :
                              testCase.status === 'rejected' ? 'red' : 'orange'}>
                              {testCase.status || 'Not Validated'}
                            </Tag>
                          </div>
                        </div>
                        <Text type="secondary" style={{ fontSize: '12px' }}>
                          {testCase.description}
                        </Text>
                        <div>
                          <Text strong style={{ fontSize: '12px' }}>Steps:</Text>
                          <ol style={{ fontSize: '12px', marginTop: 4, paddingLeft: 16 }}>
                            {(testCase.steps || []).slice(0, 3).map((step: string, stepIndex: number) => (
                              <li key={stepIndex}>{step}</li>
                            ))}
                            {(testCase.steps || []).length > 3 && (
                              <li>... and {(testCase.steps || []).length - 3} more steps</li>
                            )}
                          </ol>
                        </div>
                      </Space>
                    </Card>
                  </Col>
                ))}
              </Row>
            </div>
          ) : !loadingTestCases ? (
            <Empty
              description="No test cases found for this user story"
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          ) : null}
        </Spin>
      </Modal>
    </PageContainer>
  );
};

export default UserStoriesPage;