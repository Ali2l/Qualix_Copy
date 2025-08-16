import React, { useState, useMemo } from 'react';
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
  Empty,
  Modal
} from 'antd';
import { 
  SearchOutlined, 
  ClearOutlined, 
  ExperimentOutlined,
  FileTextOutlined,
  RocketOutlined,
  BulbOutlined,
  EyeOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { userStoriesService } from '../../services/userStories';
import TenantSelect from '../../components/admin/TenantSelect';
import ProjectSelect from '../../components/admin/ProjectSelect';

const { Text, Paragraph } = Typography;
const { Option } = Select;

interface UserStory {
  id: string;
  title: string;
  description: string;
  status: 'todo' | 'in_progress' | 'done';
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
const fetchUserStories = async (filters: FilterForm, tenantSlug?: string): Promise<UserStory[]> => {
  try {
    // Ensure project_id is always provided
    if (!filters.project) {
      throw new Error('Project selection is required');
    }
    
    // Create query parameters with AND logic
    const queryParams: any = {
      project_id: filters.project,
      limit: filters.maxResults
    };
    
    // Only add filters that have values (AND logic)
    if (filters.userStoryId) queryParams.search = filters.userStoryId;
    if (filters.status) queryParams.status = filters.status;
    if (filters.sprint) queryParams.sprint = filters.sprint;
    if (filters.release) queryParams.release = filters.release;
    
    const response = await userStoriesService.getUserStories(
      queryParams,
      tenantSlug ? { tenantSlug } : undefined
    );
    
    return (response.data || []).map((story: any) => ({
      id: story.id,
      title: story.title,
      description: story.description,
      status: story.status as 'todo' | 'in_progress' | 'done',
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

const generateTestCases = async (storyId: string, tenantSlug?: string): Promise<void> => {
  try {
    await userStoriesService.regenerateTestCases(
      storyId,
      tenantSlug ? { tenantSlug } : undefined
    );
    message.success(`Test cases generated successfully for ${storyId}`);
  } catch (error) {
    console.error('Error generating test cases:', error);
    message.error(`Failed to generate test cases for ${storyId}`);
    throw error;
  }
};

const GenerateTestCasesPage: React.FC = () => {
  const navigate = useNavigate();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [generatingStories, setGeneratingStories] = useState<Set<string>>(new Set());
  const [generatingAll, setGeneratingAll] = useState(false);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [selectedTenant, setSelectedTenant] = useState<string | undefined>(undefined);
  const [selectedProject, setSelectedProject] = useState<string>('');
  
  // Modal state
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedStory, setSelectedStory] = useState<UserStory | null>(null);
  const [generatingFromModal, setGeneratingFromModal] = useState(false);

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

  // Handle tenant change - reset dependent fields
  const handleTenantChange = async (tenant?: string) => {
    setSelectedTenant(tenant);
    // Reset project and dependent fields
    setSelectedProject('');
    setUserStories([]);
    form.setFieldsValue({
      project: undefined,
      userStoryId: undefined,
      status: undefined,
      sprint: undefined,
      release: undefined,
    });
  };

  // Handle project change - reset dependent fields
  const handleProjectChange = async (projectId: string) => {
    if (!projectId) {
      setSelectedProject('');
      setUserStories([]);
      return;
    }

    setSelectedProject(projectId);
    
    // Reset form fields except project and maxResults
    form.setFieldsValue({
      userStoryId: undefined,
      status: undefined,
      sprint: undefined,
      release: undefined
    });

    setLoading(true);
    try {
      // Fetch user stories for selected project only (no other filters)
      const stories = await fetchUserStories({ 
        project: projectId,
        maxResults: form.getFieldValue('maxResults') || 25 
      }, selectedTenant);
      setUserStories(stories);
      
      if (stories.length === 0) {
        message.info(`No user stories found for the selected project`);
      } else {
        message.success(`Found ${stories.length} user stories for the selected project`);
      }
    } catch (error) {
      console.error('Error fetching stories for project:', error);
      message.error('Failed to fetch user stories for the selected project');
    } finally {
      setLoading(false);
    }
  };

  // Fetch user stories
  const handleFetchStories = async (values: FilterForm) => {
    if (!values.project) {
      message.error('Please select a project first');
      return;
    }

    setLoading(true);
    try {
      // Log the applied filters for debugging
      console.log('Applying filters:', {
        project: values.project,
        userStoryId: values.userStoryId || 'not filtered',
        status: values.status || 'not filtered',
        sprint: values.sprint || 'not filtered',
        release: values.release || 'not filtered'
      });
      
      const stories = await fetchUserStories(values, selectedTenant);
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
      await generateTestCases(storyId, selectedTenant);
      // Navigate to generated test cases page
      navigate(`/generated-testcases?story_id=${storyId}`);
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

  // Show user story details modal
  const handleShowStoryDetails = (story: UserStory) => {
    setSelectedStory(story);
    setModalVisible(true);
  };

  // Generate test cases from modal
  const handleGenerateFromModal = async () => {
    if (!selectedStory) return;
    
    setGeneratingFromModal(true);
    try {
      await generateTestCases(selectedStory.id, selectedTenant);
      setModalVisible(false);
      // Navigate to generated test cases page
      navigate(`/generated-testcases?story_id=${selectedStory.id}`);
    } catch (error) {
      message.error(`Failed to generate test cases for ${selectedStory.id}`);
    } finally {
      setGeneratingFromModal(false);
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
      await Promise.all(userStories.map(story => generateTestCases(story.id, selectedTenant)));
      message.success(`Generated test cases for all ${userStories.length} stories`);
      // Navigate to generated test cases page with all story IDs
      const storyIds = userStories.map(s => s.id).join(',');
      navigate(`/generated-testcases?story_ids=${storyIds}`);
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
    setSelectedTenant(undefined);
    setSelectedProject('');
    message.info('Results cleared');
  };

  // Get status color
  const getStatusColor = (status: string) => {
    const colorMap = {
      todo: 'orange',
      in_progress: 'blue',
      done: 'green'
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
      title="AI Test Generation"
      subTitle="Fetch user stories and generate comprehensive test cases using AI"
    >
      {/* Filter Form */}
      <Card title="Filter User Stories" style={{ marginBottom: 24 }}>
        <Form
          form={form}
          layout="vertical" style={{ width: '100%' }}
          onFinish={handleFetchStories}
          initialValues={{
            maxResults: 25,
          }}
          onValuesChange={(changedValues) => {
            // When project changes, reset the form and update selectedProject
            if (changedValues.project !== undefined) {
              handleProjectChange(changedValues.project);
            }
            if (changedValues.tenant !== undefined) {
              handleTenantChange(changedValues.tenant);
            }
          }}
        >
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="tenant"
                label="Tenant"
                rules={[{ required: true, message: 'Please select a tenant' }]}
              >
                <TenantSelect value={selectedTenant} onChange={handleTenantChange} style={{ width: '100%' }} />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="project"
                label="Project"
                rules={[{ required: true, message: 'Please select a project' }]}
              >
                <ProjectSelect tenantSlug={selectedTenant} value={selectedProject} onChange={handleProjectChange} allowAll={false} disabled={!selectedTenant} style={{ width: '100%' }} />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="sprint"
                label="Sprint"
              >
                <Select 
                  placeholder="Select sprint" 
                  allowClear
                  options={availableSprints}
                  disabled={!selectedProject}
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="release"
                label="Release"
              >
                <Select 
                  placeholder="Select release" 
                  allowClear
                  options={availableReleases}
                  disabled={!selectedProject}
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="status"
                label="Status"
              >
                <Select 
                  placeholder="Select status" 
                  allowClear 
                  disabled={!selectedProject}
                  style={{ width: '100%' }}
                >
                  <Option value="todo">To Do</Option>
                  <Option value="in_progress">In Progress</Option>
                  <Option value="done">Done</Option>
                </Select>
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="userStoryId"
                label="User Story ID"
              >
                <Input
                  placeholder="e.g., US-001"
                  prefix={<SearchOutlined />}
                  disabled={!selectedProject}
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>

            <Col xs={24} sm={12} md={12} lg={8} xl={6}>
              <Form.Item
                name="maxResults"
                label="Max Results"
                rules={[{ required: true, message: 'Please enter max results' }]}
              >
                <InputNumber
                  min={1}
                  max={100}
                  placeholder="25"
                  style={{ width: '100%' }}
                />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={[16, 16]} style={{ marginTop: 8 }} justify="space-between" align="middle">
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
                  htmlType="button"
                  icon={<ClearOutlined />} 
                  onClick={handleClear}
                >
                  Clear
                </Button>
              </Space>
            </Col>
            <Col>
              <Text type="secondary">
                {!selectedProject ? 'Please select a tenant and project first' : ''}
              </Text>
            </Col>
          </Row>
        </Form>
      </Card>

      {/* Results Section */}
      {selectedProject && userStories.length > 0 && (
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
                Generate All with AI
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
                <Col xs={24} xl={12} key={story.id}>
                  <Card
                    size="default"
                    style={{ height: '100%' }}
                    title={
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '8px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', maxWidth: 'calc(100% - 120px)' }}>
                          <Badge 
                            count={story.id} 
                            style={{ backgroundColor: '#1890ff' }}
                          />
                          <Text 
                            strong 
                            style={{ cursor: 'pointer', color: '#1890ff', fontSize: '16px', lineHeight: '22px' }}
                            onClick={() => handleShowStoryDetails(story)}
                            ellipsis={{ tooltip: story.title }}
                          >
                            {story.title}
                          </Text>
                        </div>
                        <div>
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
                        </div>
                      </div>
                    }
                    actions={[
                      <Button
                        key="view"
                        size="middle"
                        icon={<EyeOutlined />}
                        onClick={() => handleShowStoryDetails(story)}
                      >
                        View Details
                      </Button>,
                      <Button
                        key="generate"
                        type="primary"
                        size="middle"
                        icon={<ExperimentOutlined />}
                        loading={generatingStories.has(story.id)}
                        onClick={() => handleGenerateForStory(story.id)}
                      >
                        Generate with AI
                      </Button>
                    ]}
                  >
                    <Space direction="vertical" size="middle" style={{ width: '100%', padding: '8px 0' }}>
                      <div>
                        <Space wrap>
                          <div>
                            <Text type="secondary">Sprint:</Text> <Text>{story.sprint || 'N/A'}</Text>
                          </div>
                          <Divider type="vertical" />
                          <div>
                            <Text type="secondary">Release:</Text> <Text>{story.release || 'N/A'}</Text>
                          </div>
                        </Space>
                      </div>
                      
                      <div>
                        <Text strong>Description:</Text>
                        <Paragraph 
                          ellipsis={{ rows: 3, expandable: true, symbol: 'more' }}
                          style={{ marginTop: 4, marginBottom: 8 }}
                        >
                          {story.description}
                        </Paragraph>
                      </div>
                      
                      <div>
                        <Text strong>Acceptance Criteria:</Text>
                        <ul style={{ marginTop: 8, paddingLeft: 20, marginBottom: 0 }}>
                          {story.acceptanceCriteria.slice(0, 2).map((criterion, index) => (
                            <li key={index}>
                              <Text style={{ lineHeight: '20px', display: 'block' }}>{criterion}</Text>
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
      {selectedProject && userStories.length === 0 && !loading && (
        <Card>
          <Empty 
            description="No user stories found. Use the filters above to search for stories."
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          />
        </Card>
      )}
      
      {!selectedProject && !loading && (
        <Card>
          <Empty
            description={
              <div style={{ textAlign: 'center' }}>
                <Text strong style={{ fontSize: '16px', marginBottom: '12px', display: 'block' }}>
                  Please select a tenant and project first
                </Text>
                <Text type="secondary">
                  User stories will appear here after you select a project and search
                </Text>
              </div>
            }
            image={Empty.PRESENTED_IMAGE_SIMPLE}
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
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        width={800}
        footer={[
          <Button key="cancel" onClick={() => setModalVisible(false)}>
            Cancel
          </Button>,
          <Button
            key="generate"
            type="primary"
            icon={<ExperimentOutlined />}
            loading={generatingFromModal}
            onClick={handleGenerateFromModal}
          >
            Generate with AI
          </Button>
        ]}
      >
        {selectedStory && (
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            {/* Story Header */}
            <div>
              <Space>
                <Badge 
                  count={selectedStory.status.toUpperCase()} 
                  color={getStatusColor(selectedStory.status)}
                />
                <Badge 
                  count={selectedStory.priority.toUpperCase()} 
                  color={getPriorityColor(selectedStory.priority)}
                />
              </Space>
              <Typography.Title level={4} style={{ marginTop: 8, marginBottom: 0 }}>
                {selectedStory.title}
              </Typography.Title>
            </div>

            {/* Story Metadata */}
            <Row gutter={[16, 8]}>
              <Col span={12}>
                <Text strong>Sprint:</Text> <Text>{selectedStory.sprint}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Release:</Text> <Text>{selectedStory.release}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Priority:</Text> <Text>{selectedStory.priority}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Status:</Text> <Text>{selectedStory.status}</Text>
              </Col>
            </Row>

            <Divider />

            {/* Story Description */}
            <div>
              <Typography.Title level={5}>Description</Typography.Title>
              <Paragraph>{selectedStory.description}</Paragraph>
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
    </PageContainer>
  );
};

export default GenerateTestCasesPage;