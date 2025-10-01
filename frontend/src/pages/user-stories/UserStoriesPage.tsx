import React, { useState, useEffect } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import {
  Card,
  Button,
  Space,
  Tag,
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
  ReloadOutlined,
  DeleteOutlined,
  ExclamationCircleOutlined,
  FileTextOutlined,
  CheckSquareOutlined,
  InfoCircleOutlined,
  RobotOutlined,
  DatabaseOutlined,
  CheckOutlined,
  CloseOutlined,
  GitlabOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { userStoriesService } from '../../services/userStories';
import { projectsService } from '../../services/projects';
import { generationJobsService } from '../../services/generationJobs';
import { aiProvidersService } from '../../services/aiProvidersService';
import { useRoleAccess } from '../../hooks/useRoleAccess';
import TenantSelect from '../../components/admin/TenantSelect';
import ProjectSelect from '../../components/admin/ProjectSelect';
import StoryDetailsDrawer from '../../components/user-stories/StoryDetailsDrawer';

const { Paragraph, Text } = Typography;
const { Option } = Select;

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
}

// API functions
const fetchUserStories = async (filters: SearchFilters, tenantSlug?: string): Promise<UserStory[]> => {
  try {
    if (!filters.project) {
      console.warn('Project selection is required to fetch user stories');
      return [];
    }
    
    const response = await userStoriesService.getUserStories({
      project_id: filters.project,
      limit: 100
    }, tenantSlug ? { tenantSlug } : undefined);

    return (response.data || []).map((story: any) => ({
      id: story.id,
      title: story.title,
      description: story.description,
      status: story.status,
      priority: story.priority,
      sprint: story.sprint,
      release: story.release,
      projectId: story.project_id,
      projectName: 'Loading...',
      testCasesCount: 0, // Will be populated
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
  const [deletingStories, setDeletingStories] = useState<Set<string>>(new Set());
  const [selectedTenant, setSelectedTenant] = useState<string | undefined>(undefined);
  const [selectedProjectName, setSelectedProjectName] = useState<string>('');
  const [selectedProject, setSelectedProject] = useState<string>('');

  // Modal states
  const [detailsDrawerOpen, setDetailsDrawerOpen] = useState(false);
  const [testCasesModalVisible, setTestCasesModalVisible] = useState(false);
  const [regenerateModalVisible, setRegenerateModalVisible] = useState(false);
  const [deleteModalVisible, setDeleteModalVisible] = useState(false);
  const [selectedStory, setSelectedStory] = useState<UserStory | null>(null);
  const [storyTestCases, setStoryTestCases] = useState<any[]>([]);
  const [loadingTestCases, setLoadingTestCases] = useState(false);
  const [generatingFromDrawer, setGeneratingFromDrawer] = useState(false);
  const [form] = Form.useForm();
  
  // AI Provider states for regeneration
  const [availableProviders, setAvailableProviders] = useState<any[]>([]);
  const [selectedProvider, setSelectedProvider] = useState<string>('');
  const [availableModels, setAvailableModels] = useState<any[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [isRegenerating, setIsRegenerating] = useState(false);

  // Helper to derive tenant slug from location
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

  // Initialize tenant
  useEffect(() => {
    if (!isSuperAdmin()) {
      const slug = getTenantSlugFromLocation();
      setSelectedTenant(slug);
    }
  }, [isSuperAdmin]);

  // Load AI providers when modal opens
  useEffect(() => {
    if (regenerateModalVisible) {
      const loadProviders = async () => {
        try {
          const providers = await aiProvidersService.getEnabledProviders();
          setAvailableProviders(providers || []);
          if (providers && providers.length > 0) {
            setSelectedProvider(providers[0].id);
          }
        } catch (error) {
          console.error('Failed to load AI providers:', error);
          message.error('Failed to load AI providers');
        }
      };
      loadProviders();
    }
  }, [regenerateModalVisible]);

  // Load models when provider changes
  useEffect(() => {
    if (selectedProvider) {
      const loadModels = async () => {
        try {
          const models = await aiProvidersService.getProviderModelsForGeneration(selectedProvider);
          setAvailableModels(models || []);
          if (models && models.length > 0) {
            setSelectedModel(models[0].id);
          }
        } catch (error) {
          console.error('Failed to load models:', error);
          message.error('Failed to load models');
        }
      };
      loadModels();
    }
  }, [selectedProvider]);

  // Permission checks
  const canRegenerate = () => canGenerateTestCases();
  const canDelete = () => {
    const result = canDeleteResources();
    console.log('canDelete() result:', result);
    return result;
  };

  // Fetch test case counts for stories
  const fetchTestCaseCounts = async (stories: UserStory[]) => {
    try {
      const storiesWithCounts = await Promise.all(
        stories.map(async (story) => {
          const count = await generationJobsService.getTestCaseCountByStoryId(
            story.id,
            selectedTenant ? { tenantSlug: selectedTenant } : undefined
          );
          return { ...story, testCasesCount: count };
        })
      );
      setUserStories(storiesWithCounts);
    } catch (error) {
      console.error('Error fetching test case counts:', error);
    }
  };

  // Handle regenerate test cases
  const handleRegenerate = (story: UserStory) => {
    setSelectedStory(story);
    setRegenerateModalVisible(true);
  };

  // Handle confirm regeneration
  const handleConfirmRegenerate = async () => {
    if (!selectedStory || !selectedModel) {
      message.error('Please select an AI model');
      return;
    }

    setIsRegenerating(true);
    const storyToRegenerate = selectedStory;
    
    try {
      // Delete existing test cases
      await generationJobsService.deleteTestCasesByStoryId(
        selectedStory.id,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );

      // Generate new test cases
      await generationJobsService.createJob(
        {
          modelId: selectedModel,
          storyIds: [selectedStory.id],
          params: { temperature: 0.7, maxTokens: 2000 }
        },
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );

      message.success('Test cases regenerated successfully!');
      setRegenerateModalVisible(false);
      
      // Wait a bit for generation to complete
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Refresh test case count
      const count = await generationJobsService.getTestCaseCountByStoryId(
        selectedStory.id,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );
      setUserStories(prev => prev.map(s => 
        s.id === selectedStory.id ? { ...s, testCasesCount: count } : s
      ));
      
      // Show the newly regenerated test cases
      await handleViewTestCases(storyToRegenerate);
    } catch (error) {
      console.error('Error regenerating test cases:', error);
      message.error('Failed to regenerate test cases');
    } finally {
      setIsRegenerating(false);
    }
  };

  // Removed unused handleDelete function - delete logic is inline in button onClick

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
      const testCases = await generationJobsService.getTestCasesByStoryId(
        story.id,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );
      setStoryTestCases(testCases);
    } catch (error) {
      console.error('Error loading test cases:', error);
      message.error('Failed to load test cases');
      setStoryTestCases([]);
    } finally {
      setLoadingTestCases(false);
    }
  };

  // Handle approve test case
  const handleApproveTestCase = async (testCaseId: string) => {
    try {
      await generationJobsService.updateTestCaseApproval(
        testCaseId,
        true,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );
      
      // Update local state
      setStoryTestCases(prev => prev.map(tc => 
        tc.id === testCaseId ? { ...tc, approved: true } : tc
      ));
      message.success('Test case approved');
    } catch (error) {
      console.error('Error approving test case:', error);
      message.error('Failed to approve test case');
    }
  };

  // Handle reject test case
  const handleRejectTestCase = async (testCaseId: string) => {
    try {
      await generationJobsService.updateTestCaseApproval(
        testCaseId,
        false,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );
      
      // Update local state
      setStoryTestCases(prev => prev.map(tc => 
        tc.id === testCaseId ? { ...tc, approved: false } : tc
      ));
      message.success('Test case rejected');
    } catch (error) {
      console.error('Error rejecting test case:', error);
      message.error('Failed to reject test case');
    }
  };

  // Handle approve all test cases in modal
  const handleApproveAllInModal = async () => {
    const unapprovedTestCases = storyTestCases.filter(tc => !tc.approved);
    
    if (unapprovedTestCases.length === 0) {
      message.info('All test cases are already approved');
      return;
    }

    try {
      const testCaseIds = unapprovedTestCases.map(tc => tc.id);
      const hide = message.loading(`Approving ${unapprovedTestCases.length} test cases...`, 0);
      
      await generationJobsService.bulkUpdateTestCaseApproval(
        testCaseIds,
        true,
        selectedTenant ? { tenantSlug: selectedTenant } : undefined
      );
      
      hide();
      
      // Update local state
      setStoryTestCases(prev => prev.map(tc => ({ ...tc, approved: true })));
      message.success(`Successfully approved ${unapprovedTestCases.length} test cases`);
    } catch (error) {
      console.error('Error approving all test cases:', error);
      message.error('Failed to approve all test cases');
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
    
    if (projectId) {
      setLoading(true);
      try {
        // Load project name
        try {
          const proj = await projectsService.getProject(
            projectId,
            selectedTenant ? { tenantSlug: selectedTenant } : undefined
          );
          setSelectedProjectName(proj?.name || '');
        } catch (e) {
          setSelectedProjectName('');
        }

        const filters: SearchFilters = { project: projectId };
        const stories = await fetchUserStories(filters, selectedTenant);
        
        // Fetch test case counts
        await fetchTestCaseCounts(stories);
        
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
      setUserStories([]);
    }
  };

  // Handle tenant change
  const handleTenantChange = (tenant?: string) => {
    setSelectedTenant(tenant);
    setSelectedProject('');
    setSelectedProjectName('');
    setUserStories([]);
    form.setFieldsValue({ project: undefined });
  };

  // Get color helpers
  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      'todo': 'default',
      'in_progress': 'processing',
      'done': 'success'
    };
    return colors[status] || 'default';
  };

  const getPriorityColor = (priority: string) => {
    const colors: Record<string, string> = {
      'low': 'default',
      'medium': 'blue',
      'high': 'orange',
      'critical': 'red'
    };
    return colors[priority] || 'default';
  };

  return (
    <PageContainer
      title="User Stories"
      subTitle={
        userStories.length > 0 ? (
          <Text type="secondary">
            Showing {userStories.length} user stories
            {selectedProject && selectedProjectName && ` from ${selectedProjectName}`}
          </Text>
        ) : null
      }
    >
      {/* Filters Section */}
      <Card size="small" style={{ marginBottom: 16 }}>
        <Form form={form} layout="vertical">
          <Row gutter={16}>
            {isSuperAdmin() && (
              <Col xs={24} sm={12} md={8}>
                <Form.Item label="Tenant" name="tenant">
                  <TenantSelect
                    value={selectedTenant}
                    onChange={handleTenantChange}
                  />
                </Form.Item>
              </Col>
            )}
            <Col xs={24} sm={12} md={8}>
              <Form.Item label="Project" name="project" rules={[{ required: true }]}>
                <ProjectSelect
                  value={selectedProject}
                  onChange={handleProjectChange}
                  tenantSlug={selectedTenant}
                />
              </Form.Item>
            </Col>
          </Row>
        </Form>
      </Card>

      {/* User Stories Grid */}
      <Spin spinning={loading}>
        {userStories.length > 0 ? (
          <Row gutter={[16, 16]}>
            {userStories.map((story) => (
              <Col xs={24} sm={12} lg={8} key={story.id}>
                <Card
                  size="small"
                  style={{
                    height: '400px',
                    display: 'flex',
                    flexDirection: 'column',
                    borderRadius: '12px',
                    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
                  }}
                  bodyStyle={{
                    flex: 1,
                    display: 'flex',
                    flexDirection: 'column',
                    padding: '20px'
                  }}
                >
                  {/* Header */}
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    marginBottom: '16px',
                    gap: '12px'
                  }}>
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

                  {/* Content */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                      <Badge count={story.sprint} style={{ backgroundColor: '#52c41a', fontSize: '8px' }} />
                      <Badge count={story.release} style={{ backgroundColor: '#722ed1', fontSize: '8px' }} />
                    </div>
                    <div>
                      <Text type="secondary" style={{ fontSize: '11px' }}>
                        <FileTextOutlined /> {selectedProjectName || 'Selected Project'}
                      </Text>
                    </div>
                  </div>

                  {/* Description */}
                  <div style={{
                    borderTop: '1px solid #f0f0f0',
                    marginTop: '8px',
                    paddingTop: '8px',
                    flex: 1,
                    display: 'flex',
                    flexDirection: 'column'
                  }}>
                    <div style={{ flex: 1, minHeight: '100px', maxHeight: '100px', overflow: 'hidden', marginBottom: '12px' }}>
                      <Paragraph
                        ellipsis={{ rows: 5, expandable: false }}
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

                    {/* Metadata */}
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 'auto' }}>
                      <div>
                        <Space>
                          <CheckSquareOutlined style={{ color: '#1890ff' }} />
                          <Text style={{ fontSize: '12px' }}>
                            {story.testCasesCount} test cases
                          </Text>
                        </Space>
                      </div>
                      <div>
                        <Text type="secondary" style={{ fontSize: '11px' }}>
                          Created: {new Date(story.createdAt).toLocaleDateString()}
                        </Text>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <Space.Compact style={{ width: '100%', marginTop: '16px', paddingTop: '12px', borderTop: '1px solid #f0f0f0' }}>
                    <Button
                      size="small"
                      icon={<InfoCircleOutlined />}
                      onClick={() => handleShowStoryDetails(story)}
                      style={{ flex: 1, fontSize: '11px' }}
                    >
                      Details
                    </Button>
                    <Button
                      size="small"
                      icon={<EyeOutlined />}
                      onClick={() => handleViewTestCases(story)}
                      style={{ flex: 1, fontSize: '11px' }}
                    >
                      Tests
                    </Button>
                    {canRegenerate() && (
                      <Button
                        size="small"
                        icon={<ReloadOutlined />}
                        onClick={() => handleRegenerate(story)}
                        style={{ flex: 1, fontSize: '11px' }}
                      >
                        Regen
                      </Button>
                    )}
                    {canDelete() && (
                      <Button
                        size="small"
                        danger
                        icon={<DeleteOutlined />}
                        loading={deletingStories.has(story.id)}
                        onClick={() => {
                          setSelectedStory(story);
                          setDeleteModalVisible(true);
                        }}
                        style={{ flex: 1, fontSize: '11px' }}
                      >
                        Del
                      </Button>
                    )}
                  </Space.Compact>
                </Card>
              </Col>
            ))}
          </Row>
        ) : !loading && selectedProject ? (
          <Card>
            <Empty
              description="No user stories found for this project"
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          </Card>
        ) : !loading && !selectedProject ? (
          <Card>
            <Empty
              description={
                <div style={{ textAlign: 'center' }}>
                  <Text strong style={{ fontSize: '16px', marginBottom: '12px', display: 'block' }}>
                    Please select a project
                  </Text>
                  <Text type="secondary">
                    User stories will appear here after you select a project
                  </Text>
                </div>
              }
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          </Card>
        ) : null}
      </Spin>

      {/* Story Details Drawer */}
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
            const story = userStories.find(s => s.id === id);
            if (story) {
              handleRegenerate(story);
            }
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
            key="push-gitlab"
            icon={<GitlabOutlined />}
            onClick={() => {
              message.info('Push to GitLab feature coming soon!');
            }}
            disabled={storyTestCases.length === 0}
            style={{ marginLeft: 'auto' }}
          >
            Push to GitLab
          </Button>,
          <Button
            key="approve-all"
            type="primary"
            icon={<CheckOutlined />}
            onClick={handleApproveAllInModal}
            disabled={storyTestCases.length === 0}
          >
            Approve All
          </Button>
        ]}
      >
        <Spin spinning={loadingTestCases}>
          {storyTestCases.length > 0 ? (
            <div style={{ maxHeight: '500px', overflowY: 'auto' }}>
              <Row gutter={[16, 16]}>
                {storyTestCases.map((testCase, index) => (
                  <Col xs={24} key={testCase.id || index}>
                    <Card 
                      size="small"
                      extra={
                        <Space size="small">
                          <Button
                            type="text"
                            size="small"
                            icon={<CheckOutlined style={{ color: testCase.approved ? '#52c41a' : '#8c8c8c' }} />}
                            onClick={() => handleApproveTestCase(testCase.id)}
                            style={{ 
                              padding: '4px 8px',
                              backgroundColor: testCase.approved ? '#f6ffed' : 'transparent'
                            }}
                            title="Approve"
                          />
                          <Button
                            type="text"
                            size="small"
                            icon={<CloseOutlined style={{ color: testCase.approved === false ? '#ff4d4f' : '#8c8c8c' }} />}
                            onClick={() => handleRejectTestCase(testCase.id)}
                            style={{ 
                              padding: '4px 8px',
                              backgroundColor: testCase.approved === false ? '#fff1f0' : 'transparent'
                            }}
                            title="Reject"
                          />
                          <Tag color={testCase.approved ? 'green' : testCase.approved === false ? 'red' : 'orange'}>
                            {testCase.approved ? 'Approved' : testCase.approved === false ? 'Rejected' : 'Pending'}
                          </Tag>
                        </Space>
                      }
                    >
                      <Space direction="vertical" size="small" style={{ width: '100%' }}>
                        <div>
                          <Text strong>{testCase.title}</Text>
                        </div>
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

      {/* Delete Confirmation Modal */}
      <Modal
        title={
          <Space>
            <ExclamationCircleOutlined style={{ color: '#ff4d4f' }} />
            <span>Delete User Story</span>
          </Space>
        }
        open={deleteModalVisible}
        onCancel={() => setDeleteModalVisible(false)}
        onOk={async () => {
          if (!selectedStory) return;
          
          setDeletingStories(prev => new Set(prev).add(selectedStory.id));
          try {
            await deleteUserStory(selectedStory.id, selectedTenant);
            setUserStories(prev => prev.filter(s => s.id !== selectedStory.id));
            message.success(`User story ${selectedStory.id} deleted successfully`);
            setDeleteModalVisible(false);
          } catch (error) {
            message.error('Failed to delete user story');
          } finally {
            setDeletingStories(prev => {
              const newSet = new Set(prev);
              newSet.delete(selectedStory.id);
              return newSet;
            });
          }
        }}
        okText="Delete"
        okType="danger"
        okButtonProps={{ danger: true }}
        cancelText="Cancel"
        width={500}
      >
        <div style={{ marginTop: 16 }}>
          <Text strong>Are you sure you want to delete this user story?</Text>
          {selectedStory && (
            <>
              <div style={{ 
                marginTop: 12, 
                padding: 12, 
                background: '#f5f5f5', 
                borderRadius: 6,
                borderLeft: '3px solid #1890ff'
              }}>
                <Text strong style={{ color: '#1890ff' }}>{selectedStory.id}</Text>
                <br />
                <Text>{selectedStory.title}</Text>
              </div>
              <div style={{ 
                marginTop: 12, 
                padding: 8, 
                background: '#fff7e6', 
                borderRadius: 4,
                border: '1px solid #ffd591'
              }}>
                <Text type="warning" style={{ fontSize: 12 }}>
                  <InfoCircleOutlined /> Note: Associated test cases will be kept but orphaned.
                </Text>
              </div>
            </>
          )}
        </div>
      </Modal>

      {/* Regenerate Modal */}
      <Modal
        title={
          <Space>
            <ReloadOutlined />
            <span>Regenerate Test Cases</span>
          </Space>
        }
        open={regenerateModalVisible}
        onCancel={() => setRegenerateModalVisible(false)}
        onOk={handleConfirmRegenerate}
        confirmLoading={isRegenerating}
        okText="Regenerate"
        cancelText="Cancel"
        width={600}
      >
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          <div>
            <Text strong>User Story: {selectedStory?.id}</Text>
            <br />
            <Text type="secondary">{selectedStory?.title}</Text>
          </div>

          <div style={{
            padding: '12px',
            background: '#fff7e6',
            border: '1px solid #ffd591',
            borderRadius: '4px'
          }}>
            <Space>
              <ExclamationCircleOutlined style={{ color: '#fa8c16' }} />
              <Text type="warning">
                <strong>Warning:</strong> All existing test cases for this story will be deleted and replaced with newly generated ones.
              </Text>
            </Space>
          </div>

          <div>
            <Text strong style={{ marginBottom: '8px', display: 'block' }}>Select AI Provider</Text>
            <Select
              value={selectedProvider}
              onChange={setSelectedProvider}
              style={{ width: '100%' }}
              placeholder="Choose AI provider"
            >
              {availableProviders.map(provider => (
                <Option key={provider.id} value={provider.id}>
                  <Space>
                    {provider.id === 'local_ollama' ? (
                      <DatabaseOutlined style={{ color: '#52c41a' }} />
                    ) : (
                      <RobotOutlined />
                    )}
                    {provider.name}
                    <Tag color={provider.status === 'connected' ? 'green' : 'orange'}>
                      {provider.models_count} models
                    </Tag>
                  </Space>
                </Option>
              ))}
            </Select>
          </div>

          <div>
            <Text strong style={{ marginBottom: '8px', display: 'block' }}>Select AI Model</Text>
            <Select
              value={selectedModel}
              onChange={setSelectedModel}
              style={{ width: '100%' }}
              placeholder="Choose AI model"
              disabled={!selectedProvider}
            >
              {availableModels.map(model => (
                <Option key={model.id} value={model.id}>
                  {model.name}
                </Option>
              ))}
            </Select>
          </div>
        </Space>
      </Modal>
    </PageContainer>
  );
};

export default UserStoriesPage;
