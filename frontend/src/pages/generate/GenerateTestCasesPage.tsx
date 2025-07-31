import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import { 
  Card, 
  Form, 
  Input, 
  Button, 
  Select, 
  Typography, 
  Space, 
  Row, 
  Col,
  InputNumber,
  message,
  Spin,
  Alert,
  Badge,
  Divider,
  Empty
} from 'antd';
import { 
  SearchOutlined, 
  ClearOutlined, 
  ExperimentOutlined,
  FileTextOutlined,
  RocketOutlined,
  ReloadOutlined,
  BulbOutlined
} from '@ant-design/icons';
import { userStoriesService } from '../../services/userStories';
import { projectsService } from '../../services/projects';

const { Text, Paragraph } = Typography;
const { Option } = Select;

// Interfaces
interface Project {
  id: string;
  name: string;
  description: string;
}

interface UserStory {
  id: string;
  summary: string;
  description: string;
  status: 'draft' | 'active' | 'completed' | 'archived';
  sprint: string;
  release: string;
  projectId: string;
  priority: 'low' | 'medium' | 'high' | 'critical';
  acceptanceCriteria: string[];
}

interface FilterForm {
  project: string;
  userStoryId?: string;
  status?: string;
  sprint?: string;
  release?: string;
  maxResults: number;
}

// API functions using real services
const fetchUserStories = async (filters: FilterForm): Promise<UserStory[]> => {
  try {
    const response = await userStoriesService.getUserStories({
      project_id: filters.project,
      search: filters.userStoryId,
      status: filters.status,
      sprint: filters.sprint,
      release: filters.release,
      limit: filters.maxResults
    });
    return response.data.map(story => ({
      id: story.id,
      summary: story.title,
      description: story.description,
      status: story.status as 'active' | 'draft' | 'completed',
      sprint: story.sprint,
      release: story.release,
      projectId: story.project_id,
      priority: story.priority,
      acceptanceCriteria: [
        'Acceptance criteria will be loaded from the database',
        'Multiple criteria can be defined per story',
        'Each criterion should be testable and measurable'
      ]
    }));
  } catch (error) {
    console.error('Error fetching user stories:', error);
    throw error;
  }
};

const generateTestCases = async (storyId: string): Promise<void> => {
  try {
    await userStoriesService.regenerateTestCases(storyId);
    message.success(`Test cases generated successfully for ${storyId}`);
  } catch (error) {
    console.error('Error generating test cases:', error);
    message.error(`Failed to generate test cases for ${storyId}`);
    throw error;
  }
};

const GenerateTestCasesPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [generatingStories, setGeneratingStories] = useState<Set<string>>(new Set());
  const [generatingAll, setGeneratingAll] = useState(false);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [selectedProject, setSelectedProject] = useState<string>('');
  const [projects, setProjects] = useState<Project[]>([]);
  const [loadingProjects, setLoadingProjects] = useState(true);

  // Mock data for sprints and releases (would come from API in real app)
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

  // Handle project change - reset dependent fields
  const handleProjectChange = (projectId: string) => {
    setSelectedProject(projectId);
    form.setFieldsValue({
      sprint: undefined,
      release: undefined
    });
    setUserStories([]); // Clear previous results
  };

  // Fetch user stories
  const handleFetchStories = async (values: FilterForm) => {
    if (!values.project) {
      message.error('Please select a project first');
      return;
    }

    setLoading(true);
    try {
      const stories = await fetchUserStories(values);
      setUserStories(stories);
      
      if (stories.length === 0) {
        message.info('No user stories found matching your criteria');
      } else {
        message.success(`Found ${stories.length} user stories`);
      }
    } catch (error) {
      message.error('Failed to fetch user stories');
      console.error('Error fetching stories:', error);
    } finally {
      setLoading(false);
    }
  };

  // Generate test cases for single story
  const handleGenerateForStory = async (storyId: string) => {
    setGeneratingStories(prev => new Set(prev).add(storyId));
    try {
      await generateTestCases(storyId);
    } catch (error) {
      message.error(`Failed to generate test cases for ${storyId}`);
    } finally {
      setGeneratingStories(prev => {
        const newSet = new Set(prev);
        newSet.delete(storyId);
        return newSet;
      });
    }
  };

  // Generate test cases for all stories
  const handleGenerateAll = async () => {
    if (userStories.length === 0) {
      message.warning('No user stories to generate test cases for');
      return;
    }

    setGeneratingAll(true);
    try {
      await Promise.all(userStories.map(story => generateTestCases(story.id)));
      message.success(`Generated test cases for all ${userStories.length} stories`);
    } catch (error) {
      message.error('Failed to generate test cases for some stories');
    } finally {
      setGeneratingAll(false);
    }
  };

  // Clear results
  const handleClear = () => {
    setUserStories([]);
    form.resetFields();
    setSelectedProject('');
    message.info('Results cleared');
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
      title="Generate Test Cases"
      subTitle="Fetch user stories and generate comprehensive test cases using AI"
    >
      {/* Filter Form */}
      <Card title="Filter User Stories" style={{ marginBottom: 24 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleFetchStories}
          initialValues={{ maxResults: 10 }}
        >
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={8}>
              <Form.Item
                name="project"
                label="Project"
                rules={[{ required: true, message: 'Please select a project' }]}
              >
                <Select
                  placeholder="Select a project"
                  onChange={handleProjectChange}
                  showSearch
                  optionFilterProp="children"
                  loading={loadingProjects}
                >
                  {projects.map(project => (
                    <Option key={project.id} value={project.id}>
                      {project.name}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={8}>
              <Form.Item
                name="userStoryId"
                label="Search by User Story ID"
              >
                <Input
                  placeholder="e.g., US-001"
                  prefix={<SearchOutlined />}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={8}>
              <Form.Item
                name="status"
                label="Status"
              >
                <Select placeholder="Select status" allowClear>
                  <Option value="draft">Draft</Option>
                  <Option value="active">Active</Option>
                  <Option value="completed">Completed</Option>
                  <Option value="archived">Archived</Option>
                </Select>
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={8}>
              <Form.Item
                name="sprint"
                label="Sprint"
              >
                <Select 
                  placeholder="Select sprint" 
                  allowClear
                  disabled={!selectedProject}
                >
                  {mockSprints.map(sprint => (
                    <Option key={sprint.value} value={sprint.value}>
                      {sprint.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={8}>
              <Form.Item
                name="release"
                label="Release Version"
              >
                <Select 
                  placeholder="Select release" 
                  allowClear
                  disabled={!selectedProject}
                >
                  {mockReleases.map(release => (
                    <Option key={release.value} value={release.value}>
                      {release.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={8}>
              <Form.Item
                name="maxResults"
                label="Max Results"
                rules={[{ required: true, message: 'Please enter max results' }]}
              >
                <InputNumber
                  min={1}
                  max={100}
                  placeholder="10"
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
            <Col>
              <Button 
                type="primary" 
                htmlType="submit" 
                icon={<SearchOutlined />}
                loading={loading}
              >
                Fetch Stories
              </Button>
            </Col>
            <Col>
              <Button 
                icon={<ReloadOutlined />}
                onClick={() => form.resetFields()}
              >
                Reset Form
              </Button>
            </Col>
          </Row>
        </Form>
      </Card>

      {/* Results Section */}
      {userStories.length > 0 && (
        <Card 
          title={
            <Space>
              <FileTextOutlined />
              <span>User Stories ({userStories.length})</span>
            </Space>
          }
          extra={
            <Space>
              <Button 
                type="primary" 
                icon={<RocketOutlined />}
                onClick={handleGenerateAll}
                loading={generatingAll}
              >
                Generate All
              </Button>
              <Button 
                icon={<ClearOutlined />}
                onClick={handleClear}
              >
                Clear
              </Button>
            </Space>
          }
          style={{ marginBottom: 24 }}
        >
          <Spin spinning={loading}>
            <Row gutter={[16, 16]}>
              {userStories.map(story => (
                <Col xs={24} lg={12} key={story.id}>
                  <Card
                    size="small"
                    title={
                      <Space>
                        <Badge 
                          count={story.id} 
                          style={{ backgroundColor: '#1890ff' }}
                        />
                        <Text strong>{story.summary}</Text>
                      </Space>
                    }
                    extra={
                      <Space>
                        <Badge 
                          count={story.status.toUpperCase()} 
                          color={getStatusColor(story.status)}
                        />
                        <Badge 
                          count={story.priority.toUpperCase()} 
                          color={getPriorityColor(story.priority)}
                        />
                      </Space>
                    }
                    actions={[
                      <Button
                        key="generate"
                        type="primary"
                        size="small"
                        icon={<ExperimentOutlined />}
                        loading={generatingStories.has(story.id)}
                        onClick={() => handleGenerateForStory(story.id)}
                      >
                        Generate Test Cases
                      </Button>
                    ]}
                  >
                    <Space direction="vertical" size="small" style={{ width: '100%' }}>
                      <div>
                        <Text type="secondary">Sprint:</Text> <Text>{story.sprint}</Text>
                        <Divider type="vertical" />
                        <Text type="secondary">Release:</Text> <Text>{story.release}</Text>
                      </div>
                      
                      <Paragraph ellipsis={{ rows: 2, expandable: true }}>
                        {story.description}
                      </Paragraph>
                      
                      <div>
                        <Text strong>Acceptance Criteria:</Text>
                        <ul style={{ marginTop: 8, paddingLeft: 20 }}>
                          {story.acceptanceCriteria.slice(0, 2).map((criteria, index) => (
                            <li key={index}>
                              <Text type="secondary" style={{ fontSize: '12px' }}>
                                {criteria}
                              </Text>
                            </li>
                          ))}
                          {story.acceptanceCriteria.length > 2 && (
                            <li>
                              <Text type="secondary" style={{ fontSize: '12px' }}>
                                +{story.acceptanceCriteria.length - 2} more criteria...
                              </Text>
                            </li>
                          )}
                        </ul>
                      </div>
                    </Space>
                  </Card>
                </Col>
              ))}
            </Row>
          </Spin>
        </Card>
      )}

      {/* Empty State */}
      {!loading && userStories.length === 0 && (
        <Card>
          <Empty
            image={Empty.PRESENTED_IMAGE_SIMPLE}
            description={
              <Space direction="vertical">
                <Text type="secondary">No user stories found</Text>
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  Select a project and click "Fetch Stories" to get started
                </Text>
              </Space>
            }
          />
        </Card>
      )}

      {/* Help Section */}
      <Card 
        title={
          <Space>
            <BulbOutlined />
            <span>Tips for Better Results</span>
          </Space>
        }
        size="small"
        style={{ marginTop: 24 }}
      >
        <Row gutter={[16, 16]}>
          <Col xs={24} md={8}>
            <Alert
              message="Filter Effectively"
              description="Use specific filters to narrow down user stories and get more relevant results."
              type="info"
              showIcon
            />
          </Col>
          <Col xs={24} md={8}>
            <Alert
              message="Review Before Generation"
              description="Check user story details and acceptance criteria before generating test cases."
              type="success"
              showIcon
            />
          </Col>
          <Col xs={24} md={8}>
            <Alert
              message="Batch Processing"
              description="Use 'Generate All' for multiple stories or generate individually for better control."
              type="warning"
              showIcon
            />
          </Col>
        </Row>
      </Card>
    </PageContainer>
  );
};

export default GenerateTestCasesPage;