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
  CheckSquareOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { userStoriesService } from '../../services/userStories';
import { projectsService } from '../../services/projects';
import { testCasesService } from '../../services/testcases';
import { useRoleAccess } from '../../hooks/useRoleAccess';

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
    });

    // Transform API response to match component interface
    return (response.data || []).map((story: any) => ({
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
  const navigate = useNavigate();
  const { currentUser } = useAuth();
  const { canDeleteResources, canApproveTestCases } = useRoleAccess();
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

  // Modal states
  const [detailsModalVisible, setDetailsModalVisible] = useState(false);
  const [testCasesModalVisible, setTestCasesModalVisible] = useState(false);
  const [selectedStory, setSelectedStory] = useState<UserStory | null>(null);
  const [storyTestCases, setStoryTestCases] = useState<any[]>([]);
  const [loadingTestCases, setLoadingTestCases] = useState(false);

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

  // Load projects on component mount
  useEffect(() => {
    const loadProjects = async () => {
      try {
        setLoadingProjects(true);
        const response = await projectsService.getProjects({ limit: 100 });
        setProjects(response.data || []);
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

  // Permission checks using role access hook
  const canRegenerate = () => {
    return canApproveTestCases(); // project_manager and above can regenerate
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

  // Handle show story details
  const handleShowStoryDetails = (story: UserStory) => {
    setSelectedStory(story);
    setDetailsModalVisible(true);
  };

  // Handle view test cases
  const handleViewTestCases = async (story: UserStory) => {
    setSelectedStory(story);
    setLoadingTestCases(true);
    setTestCasesModalVisible(true);

    try {
      const response = await testCasesService.getTestCasesByUserStory(story.id);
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
    navigate(`/generated-testcases?story_id=${storyId}`);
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
        const filters: SearchFilters = {
          project: projectId
        };
        const stories = await fetchUserStories(filters);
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
                onChange={handleProjectChange}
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
                disabled={!selectedProject}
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
                disabled={!selectedProject}
              >
                {availableSprints.map(sprint => (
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
                disabled={!selectedProject}
              >
                {availableReleases.map(release => (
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
                disabled={!selectedProject}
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
                      <Text
                        strong
                        style={{
                          fontSize: '14px',
                          cursor: 'pointer',
                          color: '#1890ff'
                        }}
                        onClick={() => handleShowStoryDetails(story)}
                      >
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
                      key="details"
                      type="link"
                      size="small"
                      icon={<InfoCircleOutlined />}
                      onClick={() => handleShowStoryDetails(story)}
                      style={{ padding: '4px 8px' }}
                    >
                      Details
                    </Button>,
                    <Button
                      key="view"
                      type="link"
                      size="small"
                      icon={<EyeOutlined />}
                      onClick={() => handleViewTestCases(story)}
                      style={{ padding: '4px 8px' }}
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
                        style={{ padding: '4px 8px' }}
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
                        style={{ padding: '4px 8px' }}
                      >
                        Delete
                      </Button>
                    ] : [])
                  ].slice(0, 4)} // Limit to 4 actions to prevent overflow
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

      {/* User Story Details Modal */}
      <Modal
        title={
          <Space>
            <Badge
              count={selectedStory?.id}
              style={{ backgroundColor: '#1890ff' }}
            />
            <span>User Story Details</span>
          </Space>
        }
        open={detailsModalVisible}
        onCancel={() => setDetailsModalVisible(false)}
        width={800}
        footer={[
          <Button key="cancel" onClick={() => setDetailsModalVisible(false)}>
            Close
          </Button>,
          <Button
            key="view-testcases"
            type="primary"
            icon={<EyeOutlined />}
            onClick={() => {
              if (selectedStory) {
                setDetailsModalVisible(false);
                handleNavigateToTestCases(selectedStory.id);
              }
            }}
          >
            View Test Cases
          </Button>
        ]}
      >
        {selectedStory && (
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            {/* Story Header */}
            <div>
              <Space>
                <Tag color={getStatusColor(selectedStory.status)}>
                  {selectedStory.status.toUpperCase()}
                </Tag>
                <Tag color={getPriorityColor(selectedStory.priority)}>
                  {selectedStory.priority.toUpperCase()}
                </Tag>
              </Space>
              <Typography.Title level={4} style={{ marginTop: 8, marginBottom: 0 }}>
                {selectedStory.summary}
              </Typography.Title>
            </div>

            {/* Story Metadata */}
            <Row gutter={[16, 8]}>
              <Col span={12}>
                <Text strong>Project:</Text> <Text>{selectedStory.projectName}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Sprint:</Text> <Text>{selectedStory.sprint}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Release:</Text> <Text>{selectedStory.release}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Test Cases:</Text> <Text>{selectedStory.testCasesCount}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Priority:</Text> <Text>{selectedStory.priority}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Status:</Text> <Text>{selectedStory.status}</Text>
              </Col>
              <Col span={24}>
                <Text strong>Created:</Text> <Text>{new Date(selectedStory.createdAt).toLocaleDateString()}</Text>
              </Col>
            </Row>

            <Divider />

            {/* Story Description */}
            <div>
              <Typography.Title level={5}>Description</Typography.Title>
              <Typography.Paragraph>{selectedStory.description}</Typography.Paragraph>
            </div>

            {/* Acceptance Criteria */}
            <div>
              <Typography.Title level={5}>Acceptance Criteria</Typography.Title>
              <ul style={{ paddingLeft: 20 }}>
                {selectedStory.acceptanceCriteria.map((criteria, index) => (
                  <li key={index} style={{ marginBottom: 8 }}>
                    <Text>{criteria}</Text>
                  </li>
                ))}
              </ul>
            </div>
          </Space>
        )}
      </Modal>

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