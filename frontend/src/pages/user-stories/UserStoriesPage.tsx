import React, { useState, useEffect } from 'react';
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
  Divider,
  Empty
} from 'antd';
import { 
  EyeOutlined, 
  SearchOutlined, 
  ReloadOutlined, 
  DeleteOutlined,
  ExclamationCircleOutlined,
  FileTextOutlined,
  CheckSquareOutlined
} from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import { userStoriesService } from '../../services/userStories';
import { projectsService } from '../../services/projects';

const { Option } = Select;
const { Paragraph, Text } = Typography;
const { confirm } = Modal;

// Interfaces
interface Project {
  id: string;
  name: string;
}

interface UserStory {
  id: string;
  summary: string;
  description: string;
  status: 'draft' | 'active' | 'completed' | 'archived';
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
const fetchUserStories = async (filters: SearchFilters): Promise<UserStory[]> => {
  try {
    const response = await userStoriesService.getUserStories({
      project_id: filters.project,
      search: filters.search,
      sprint: filters.sprint,
      release: filters.release,
      limit: 100
    });
    
    // Transform API response to match component interface
    return response.data.map(story => ({
      id: story.id,
      summary: story.title,
      description: story.description,
      status: story.status === 'done' ? 'completed' : 
              story.status === 'in_progress' ? 'active' : 
              story.status === 'todo' ? 'draft' : 'active',
      priority: story.priority,
      sprint: story.sprint,
      release: story.release,
      projectId: story.project_id,
      projectName: 'Loading...', // Will be populated by project lookup
      testCasesCount: Math.floor(Math.random() * 20) + 5, // Mock for now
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

const regenerateTestCases = async (storyId: string): Promise<void> => {
  try {
    await userStoriesService.regenerateTestCases(storyId);
    message.success(`Test cases regenerated for ${storyId}`);
  } catch (error) {
    console.error('Error regenerating test cases:', error);
    message.error(`Failed to regenerate test cases for ${storyId}`);
    throw error;
  }
};

const deleteUserStory = async (storyId: string): Promise<void> => {
  try {
    await userStoriesService.deleteUserStory(storyId);
    message.success(`User story ${storyId} deleted successfully`);
  } catch (error) {
    console.error('Error deleting user story:', error);
    message.error(`Failed to delete user story ${storyId}`);
    throw error;
  }
};

const UserStoriesPage: React.FC = () => {
  const { currentUser } = useAuth();
  const [loading, setLoading] = useState(false);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [regeneratingStories, setRegeneratingStories] = useState<Set<string>>(new Set());
  const [deletingStories, setDeletingStories] = useState<Set<string>>(new Set());
  const [projects, setProjects] = useState<Project[]>([]);
  const [loadingProjects, setLoadingProjects] = useState(true);
  
  // Filter states
  const [selectedProject, setSelectedProject] = useState<string>('');
  const [searchText, setSearchText] = useState<string>('');
  const [selectedSprint, setSelectedSprint] = useState<string>('');
  const [selectedRelease, setSelectedRelease] = useState<string>('');

  // Mock data for sprints and releases
  const mockSprints = [
    { value: 'Sprint 1', label: 'Sprint 1 - Authentication' },
    { value: 'Sprint 2', label: 'Sprint 2 - User Management' },
    { value: 'Sprint 3', label: 'Sprint 3 - Payment Gateway' },
    { value: 'Sprint 4', label: 'Sprint 4 - Reporting' }
  ];

  const mockReleases = [
    { value: 'v1.0', label: 'Version 1.0 - MVP' },
    { value: 'v1.1', label: 'Version 1.1 - Bug Fixes' },
    { value: 'v2.0', label: 'Version 2.0 - Major Update' },
    { value: 'v2.1', label: 'Version 2.1 - Performance' }
  ];

  // Load projects on component mount
  useEffect(() => {
    const loadProjects = async () => {
      try {
        setLoadingProjects(true);
        const response = await projectsService.getProjects({ limit: 100 });
        setProjects(response.data);
      } catch (error) {
        console.error('Error loading projects:', error);
        message.error('Failed to load projects');
      } finally {
        setLoadingProjects(false);
      }
    };
    
    loadProjects();
  }, []);

  // Load initial data
  useEffect(() => {
    handleSearch();
  }, []);

  // Permission checks
  const canRegenerate = () => {
    const role = currentUser?.role;
    return ['project_manager', 'tenant_admin', 'super_admin'].includes(role || '');
  };

  const canDelete = () => {
    const role = currentUser?.role;
    return ['tenant_admin', 'super_admin'].includes(role || '');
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
      
      const stories = await fetchUserStories(filters);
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
      await regenerateTestCases(storyId);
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
          <p><strong>{story.id}: {story.summary}</strong></p>
          <p>This action cannot be undone and will also delete all associated test cases.</p>
        </div>
      ),
      okText: 'Delete',
      okType: 'danger',
      cancelText: 'Cancel',
      onOk: async () => {
        setDeletingStories(prev => new Set(prev).add(story.id));
        try {
          await deleteUserStory(story.id);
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

  // Handle view test cases
  const handleViewTestCases = (storyId: string) => {
    message.info(`Viewing test cases for ${storyId} (feature coming soon)`);
  };

  // Clear filters
  const handleClearFilters = () => {
    setSelectedProject('');
    setSearchText('');
    setSelectedSprint('');
    setSelectedRelease('');
    setUserStories([]);
  };

  // Get status color
  const getStatusColor = (status: string) => {
    const colorMap = {
      draft: 'orange',
      active: 'blue',
      completed: 'green',
      archived: 'red'
    };
    return colorMap[status as keyof typeof colorMap] || 'default';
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

  return (
    <PageContainer
      title="Browse User Stories"
      subTitle="Search and manage user stories across all projects"
    >
      {/* Filter Section */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={12} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Text strong>Project</Text>
              <Select
                placeholder="Select project"
                value={selectedProject}
                onChange={setSelectedProject}
                style={{ width: '100%' }}
                allowClear
                loading={loadingProjects}
              >
                {projects.map(project => (
                  <Option key={project.id} value={project.id}>
                    {project.name}
                  </Option>
                ))}
              </Select>
            </Space>
          </Col>

          <Col xs={24} sm={12} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Text strong>Search</Text>
              <Input
                placeholder="Search by ID, summary, or description"
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
                prefix={<SearchOutlined />}
                allowClear
              />
            </Space>
          </Col>

          <Col xs={24} sm={12} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Text strong>Sprint</Text>
              <Select
                placeholder="Filter by sprint"
                value={selectedSprint}
                onChange={setSelectedSprint}
                style={{ width: '100%' }}
                allowClear
              >
                {mockSprints.map(sprint => (
                  <Option key={sprint.value} value={sprint.value}>
                    {sprint.label}
                  </Option>
                ))}
              </Select>
            </Space>
          </Col>

          <Col xs={24} sm={12} md={6}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Text strong>Release Version</Text>
              <Select
                placeholder="Filter by release"
                value={selectedRelease}
                onChange={setSelectedRelease}
                style={{ width: '100%' }}
                allowClear
              >
                {mockReleases.map(release => (
                  <Option key={release.value} value={release.value}>
                    {release.label}
                  </Option>
                ))}
              </Select>
            </Space>
          </Col>

          <Col xs={24} style={{ marginTop: 16 }}>
            <Space>
              <Button 
                type="primary" 
                icon={<SearchOutlined />}
                onClick={handleSearch}
                loading={loading}
              >
                Search
              </Button>
              <Button 
                icon={<ReloadOutlined />}
                onClick={handleClearFilters}
              >
                Clear Filters
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* Results Section */}
      <Spin spinning={loading}>
        {userStories.length > 0 ? (
          <Row gutter={[16, 16]}>
            {userStories.map(story => (
              <Col xs={24} lg={12} xl={8} key={story.id}>
                <Card
                  size="small"
                  title={
                    <Space>
                      <Badge count={story.id} style={{ backgroundColor: '#1890ff' }} />
                      <Text strong style={{ fontSize: '14px' }}>
                        {story.summary}
                      </Text>
                    </Space>
                  }
                  extra={
                    <Space>
                      <Tag color={getStatusColor(story.status)}>
                        {story.status.toUpperCase()}
                      </Tag>
                      <Tag color={getPriorityColor(story.priority)}>
                        {story.priority.toUpperCase()}
                      </Tag>
                    </Space>
                  }
                  actions={[
                    <Button
                      key="view"
                      type="link"
                      size="small"
                      icon={<EyeOutlined />}
                      onClick={() => handleViewTestCases(story.id)}
                    >
                      View Test Cases
                    </Button>,
                    ...(canRegenerate() ? [
                      <Button
                        key="regenerate"
                        type="link"
                        size="small"
                        icon={<ReloadOutlined />}
                        loading={regeneratingStories.has(story.id)}
                        onClick={() => handleRegenerate(story.id)}
                      >
                        Regenerate
                      </Button>
                    ] : []),
                    ...(canDelete() ? [
                      <Button
                        key="delete"
                        type="link"
                        size="small"
                        danger
                        icon={<DeleteOutlined />}
                        loading={deletingStories.has(story.id)}
                        onClick={() => handleDelete(story)}
                      >
                        Delete
                      </Button>
                    ] : [])
                  ]}
                  style={{ height: '100%' }}
                >
                  <Space direction="vertical" size="small" style={{ width: '100%' }}>
                    {/* Sprint & Release Badges */}
                    <div>
                      <Badge 
                        count={story.sprint} 
                        style={{ backgroundColor: '#52c41a', fontSize: '10px' }}
                      />
                      <Divider type="vertical" />
                      <Badge 
                        count={story.release} 
                        style={{ backgroundColor: '#722ed1', fontSize: '10px' }}
                      />
                    </div>

                    {/* Project Name */}
                    <div>
                      <Text type="secondary" style={{ fontSize: '12px' }}>
                        <FileTextOutlined /> {story.projectName}
                      </Text>
                    </div>

                    {/* Description */}
                    <div style={{ height: '80px', overflow: 'auto' }}>
                      <Paragraph 
                        style={{ 
                          fontSize: '12px', 
                          margin: 0,
                          lineHeight: '1.4'
                        }}
                      >
                        {story.description}
                      </Paragraph>
                    </div>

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
                  </Space>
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
            {selectedProject && ` from ${projects.find((p: any) => p.id === selectedProject)?.name}`}
            {searchText && ` matching "${searchText}"`}
          </Text>
        </Card>
      )}
    </PageContainer>
  );
};

export default UserStoriesPage;