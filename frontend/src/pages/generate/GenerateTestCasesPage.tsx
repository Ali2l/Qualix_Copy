import React, { useState, useEffect, useMemo } from 'react';
import { PageContainer } from '@ant-design/pro-components';
import {
  Card,
  Button,
  Typography,
  Form,
  Select,
  Space,
  Row,
  Col,
  Modal,
  Tag,
  Divider,
  Progress,
  Alert,
  message,
  Spin,
  Badge,
  Collapse,
  Input,
  InputNumber,
  Empty
} from 'antd';
import {
  EyeOutlined,
  InfoCircleOutlined,
  ClearOutlined,
  SearchOutlined,
  ExperimentOutlined,
  FileTextOutlined,
  RobotOutlined,
  CheckOutlined,
  SyncOutlined,
  CloseOutlined,
  DatabaseOutlined,
  HistoryOutlined,
  RocketOutlined,
  BulbOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { userStoriesService } from '../../services/userStories';
import TenantSelect from '../../components/admin/TenantSelect';
import ProjectSelect from '../../components/admin/ProjectSelect';
import { generationJobsService } from '../../services/generationJobs';
import { aiProvidersService } from '../../services/aiProvidersService';
import { projectMemoryService, GenerationContext } from '../../services/projectMemoryService';
import { useAdminDashboardProjects } from '../../hooks/queries/useAdminDashboard';

const { Text, Paragraph } = Typography;
const { Option } = Select;
const { Panel } = Collapse;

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
  testCasesCount?: number;
  createdAt?: string;
  created_at?: string;
}

interface FilterForm {
  project: string;
  userStoryId?: string;
  status?: string;
  sprint?: string;
  release?: string;
  maxResults: number;
}

interface AIModel {
  id: string;
  name: string;
  provider: 'default' | 'openai' | 'anthropic' | 'local';
  description: string;
  enabled: boolean;
}

interface GenerationJob {
  id: string | null;
  status: 'queued' | 'running' | 'completed' | 'failed' | 'existing_found';
  modelId: string;
  modelName: string;
  storyIds: string[];
  totalStories: number;
  processedStories: number;
  successCount: number;
  errorCount: number;
  createdAt: string;
  completedAt?: string;
  error?: string;
  message?: string;
  existingTestCases?: TestCase[];
}

interface TestCase {
  id: string;
  storyId: string;
  title: string;
  steps: string[];
  expected: string;
  approved: boolean;
  jobId: string;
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

// This will be moved inside the component to access setCurrentJob

const GenerateTestCasesPage: React.FC = () => {
  const navigate = useNavigate();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [userStories, setUserStories] = useState<UserStory[]>([]);
  const [selectedTenant, setSelectedTenant] = useState<string | undefined>(undefined);
  const [selectedProject, setSelectedProject] = useState<string>('');
  const [selectedProjectName, setSelectedProjectName] = useState<string>('');
  
  // Get projects data to resolve project names
  const { data: projects = [] } = useAdminDashboardProjects(selectedTenant);
  
  // Modal state
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedStory, setSelectedStory] = useState<UserStory | null>(null);
  const [generatingFromModal, setGeneratingFromModal] = useState(false);
  
  // AI Model and Job Management
  const [availableModels, setAvailableModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [currentJob, setCurrentJob] = useState<GenerationJob | null>(null);
  // const [generatedTestCases, setGeneratedTestCases] = useState<TestCase[]>([]);
  // const [selectedTestCases, setSelectedTestCases] = useState<Set<string>>(new Set());
  
  // AI Memory Context - removed global state as each card should have its own context
  
  // Generation state
  const [generatingStories, setGeneratingStories] = useState<Set<string>>(new Set());
  const [generatingAll, setGeneratingAll] = useState(false);

  // Update project name when projects data loads and we have a selected project
  useEffect(() => {
    if (selectedProject && projects.length > 0) {
      const project = projects.find(p => p.id === selectedProject);
      if (project && project.name !== selectedProjectName) {
        setSelectedProjectName(project.name);
      }
    }
  }, [projects, selectedProject, selectedProjectName]);
  


  // AI Memory Context Display Component
  const AIMemoryContextCard: React.FC<{ storyId: string; projectId: string }> = React.memo(({ storyId, projectId }) => {
    const [generationContext, setGenerationContext] = useState<GenerationContext | null>(null);
    const [contextLoading, setContextLoading] = useState(false);

    useEffect(() => {
      const loadContext = async () => {
        if (!storyId || !projectId) return;
        
        setContextLoading(true);
        try {
          const context = await projectMemoryService.getGenerationContext(storyId, projectId);
          setGenerationContext(context);
        } catch (error) {
          console.error('Failed to load generation context:', error);
          message.error('Failed to load AI memory context');
        } finally {
          setContextLoading(false);
        }
      };

      loadContext();
    }, [storyId, projectId]);

    if (!generationContext && !contextLoading) return null;

    return (
      <Card 
        size="small" 
        title={
          <Space>
            <RobotOutlined style={{ color: '#1890ff' }} />
            <Text strong>AI Memory Context</Text>
            {contextLoading && <Spin size="small" />}
          </Space>
        }
        style={{ marginBottom: 16 }}
      >
        <Collapse ghost size="small">
          <Panel 
            header={
              <Space>
                <DatabaseOutlined />
                <Text>Project Knowledge ({(generationContext as any)?.project_context?.business_rules?.length || 0} facts)</Text>
              </Space>
            } 
            key="facts"
          >
            {(generationContext as any)?.project_context?.business_rules?.map((fact: string, index: number) => (
              <Tag key={index} style={{ marginBottom: 4 }}>{fact}</Tag>
            ))}
          </Panel>
          
          <Panel 
            header={
              <Space>
                <HistoryOutlined />
                <Text>Related Stories ({generationContext?.story_context?.related_stories?.length || 0} stories)</Text>
              </Space>
            } 
            key="stories"
          >
            {generationContext?.story_context?.related_stories?.map((story: any, index: number) => (
              <div key={index} style={{ marginBottom: 8 }}>
                <Text strong>{story.title || 'Related Story'}</Text>
                <br />
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  Score: {story.similarity_score?.toFixed(2) || 'N/A'}
                </Text>
              </div>
            ))}
          </Panel>
          
          <Panel 
            header={
              <Space>
                <InfoCircleOutlined />
                <Text>Test Patterns ({generationContext?.global_patterns?.length || 0} patterns)</Text>
              </Space>
            } 
            key="patterns"
          >
            {generationContext?.global_patterns?.map((pattern: any, index: number) => (
              <div key={index} style={{ marginBottom: 8 }}>
                <Badge 
                  count={pattern.success_rate ? `${Math.round(pattern.success_rate * 100)}%` : '100%'} 
                  style={{ backgroundColor: '#52c41a' }}
                />
                <Text style={{ marginLeft: 8 }}>{pattern.pattern_name || 'Test Pattern'}</Text>
              </div>
            ))}
          </Panel>
        </Collapse>
        
        {generationContext && (
          <div style={{ marginTop: 12, padding: '8px 12px', backgroundColor: '#f6ffed', borderRadius: 4 }}>
            <Text type="secondary" style={{ fontSize: '12px' }}>
              <CheckOutlined style={{ color: '#52c41a', marginRight: 4 }} />
              AI will use this context to generate more accurate and consistent test cases
            </Text>
          </div>
        )}
      </Card>
    );
  });

  // Generate test cases using AI model
  const generateTestCases = async (storyIds: string[], modelId: string, tenantSlug?: string) => {
    try {
      const job = await generationJobsService.createJob(
        {
          storyIds: storyIds,
          modelId: modelId,
          params: {
            temperature: 0.7,
            maxTokens: 2000
          }
        },
        tenantSlug ? { tenantSlug } : undefined
      );
      
      // Check if existing test cases were found
      if (job.status === 'existing_found') {
        message.info(job.message || 'Found existing test cases for this story. Redirecting to test cases...');
        console.log('Existing test cases found:', job.existingTestCases);
        
        // Set the existing test cases to display them immediately
        if (job.existingTestCases) {
          // Existing test cases are handled by the generation job status
        }
        
        // Navigate to generated test cases page even when existing test cases found
        setTimeout(() => {
          navigate(`/generated-testcases?existing=true&tenant=${tenantSlug}`, {
            state: { 
              existingTestCases: job.existingTestCases,
              storyIds: storyIds,
              jobInfo: {
                id: null,
                status: 'existing_found',
                storyIds: storyIds,
                totalStories: storyIds.length,
                message: job.message || `Found existing test cases for ${storyIds.length} stories`
              }
            }
          });
        }, 1000);
        
        return job;
      }
      
      message.success(`Generation job created with ID: ${job.id}`);
      
      // Job will be processed in background
      console.log('Job created successfully:', job.id);
      
      return job;
      
    } catch (error) {
      console.error('Error creating generation job:', error);
      message.error('Failed to create generation job');
      throw error;
    }
  };


  // Load available AI models from saved AI provider configurations
  useEffect(() => {
    const loadModels = async () => {
      try {
        console.log('Loading AI models from saved provider configurations...');
        const savedModels = await aiProvidersService.getAvailableModelsForGeneration();
        
        // Also get fallback models from generation service
        const fallbackModels = await generationJobsService.getAvailableModels(
          selectedTenant ? { tenantSlug: selectedTenant } : undefined
        );
        
        console.log('Received saved models:', savedModels);
        console.log('Received fallback models:', fallbackModels);
        
        // Map saved models to AIModel interface format
        const mappedSavedModels: AIModel[] = savedModels.map(model => ({
          id: model.id,
          name: model.name,
          provider: model.provider === 'openai' ? 'openai' : 
                   model.provider === 'anthropic' ? 'anthropic' : 
                   model.provider === 'local' ? 'local' : 'default',
          description: model.description,
          enabled: model.enabled
        }));

        // Combine saved models with fallback models
        const allModels: AIModel[] = [
          ...mappedSavedModels,
          ...fallbackModels.filter((fallback: any) => 
            !mappedSavedModels.find(saved => saved.id === fallback.id)
          )
        ];
        
        if (allModels && allModels.length > 0) {
          const enabledModels = allModels.filter((m: any) => m.enabled !== false);
          setAvailableModels(enabledModels);
          
          // Auto-select first available model if none selected
          if (enabledModels.length > 0 && !selectedModel) {
            setSelectedModel(enabledModels[0].id);
            console.log('Auto-selected model:', enabledModels[0].id);
          }
          
          const savedCount = savedModels.length;
          const fallbackCount = enabledModels.length - savedCount;
          message.success(`Loaded ${savedCount} models from saved configurations${fallbackCount > 0 ? ` + ${fallbackCount} fallback models` : ''}`);
        } else {
          setAvailableModels([]);
          message.warning('No AI models available. Please configure AI providers in the AI Providers page.');
        }
      } catch (error) {
        console.error('Failed to load AI models:', error);
        setAvailableModels([]);
        message.error('Failed to load AI models. Please check your AI provider configurations.');
      }
    };
    
    loadModels();
  }, [selectedTenant, selectedModel]);

  // Poll current job status if there's an active job
  useEffect(() => {
    if (!currentJob || currentJob.status === 'completed' || currentJob.status === 'failed') {
      return;
    }
    
    const pollJob = async () => {
      try {
        // Skip polling if no job ID (existing test cases case)
        if (!currentJob.id) {
          return;
        }
        
        const updatedJob = await generationJobsService.getJobStatus(
          currentJob.id,
          selectedTenant ? { tenantSlug: selectedTenant } : undefined
        );
        setCurrentJob(updatedJob);
        
        // Load test cases if job completed
        if (updatedJob.status === 'completed' && updatedJob.id) {
          await generationJobsService.getJobTestCases(
            updatedJob.id,
            selectedTenant ? { tenantSlug: selectedTenant } : undefined
          );
          // Test cases are handled by the generation job status
        }
      } catch (error) {
        console.error('Error polling job status:', error);
      }
    };
    
    const interval = setInterval(pollJob, 2000); // Poll every 2 seconds
    return () => clearInterval(interval);
  }, [currentJob, selectedTenant]);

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
  const handleProjectChange = async (projectId: string, projectName?: string) => {
    if (!projectId) {
      setSelectedProject('');
      setSelectedProjectName('');
      setUserStories([]);
      return;
    }

    setSelectedProject(projectId);
    
    // Set project name - try to get it from projects data
    const project = projects.find(p => p.id === projectId);
    if (project) {
      setSelectedProjectName(project.name);
    } else if (projectName) {
      setSelectedProjectName(projectName);
    } else {
      // Use a fallback project name
      setSelectedProjectName(`Project ${projectId.slice(-8)}`);
    }
    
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
    if (!selectedModel) {
      message.error('Please select an AI model first');
      return;
    }
    
    setGeneratingStories(prev => new Set(prev).add(storyId));
    try {
      const job = await generateTestCases([storyId], selectedModel, selectedTenant);
      message.success('AI generation started! Redirecting to results...');
      
      // Navigate to generated test cases page with job ID (skip if existing test cases found)
      if (job.status !== 'existing_found') {
        setTimeout(() => {
          navigate(`/generated-testcases?job_id=${job.id}&tenant=${selectedTenant}`);
        }, 1000);
      }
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
    if (!selectedStory || !selectedModel) {
      message.error('Please select an AI model first');
      return;
    }
    
    setGeneratingFromModal(true);
    try {
      const job = await generateTestCases([selectedStory.id], selectedModel, selectedTenant);
      message.success('AI generation started! Redirecting to results...');
      setModalVisible(false);
      
      // Navigate to generated test cases page with job ID (skip if existing test cases found)
      if (job.status !== 'existing_found') {
        setTimeout(() => {
          navigate(`/generated-testcases?job_id=${job.id}&tenant=${selectedTenant}`);
        }, 1000);
      }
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
    
    if (!selectedModel) {
      message.error('Please select an AI model first');
      return;
    }

    setGeneratingAll(true);
    try {
      const storyIds = userStories.map(s => s.id);
      const job = await generateTestCases(storyIds, selectedModel, selectedTenant);
      message.success(`AI generation started for ${storyIds.length} stories! Redirecting to results...`);
      
      // Navigate to generated test cases page with job ID (skip if existing test cases found)
      if (job.status !== 'existing_found') {
        setTimeout(() => {
          navigate(`/generated-testcases?job_id=${job.id}&tenant=${selectedTenant}`);
        }, 1000);
      }
    } catch (error) {
      message.error('Failed to generate test cases for stories');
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
    setCurrentJob(null);
    // setGeneratedTestCases([]);
    // setSelectedTestCases(new Set());
    message.info('Results cleared');
  };

  // Test case approval handlers - placeholder for future implementation
  // const handleTestCaseApproval = async (testCaseId: string, approved: boolean) => {
  //   // Implementation will be added when approval functionality is needed
  // };
  // const handleBulkApproval = async (approved: boolean) => {
  //   // Implementation will be added when bulk approval functionality is needed
  // };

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

  // Get job status color and icon
  const getJobStatusDisplay = (status: string) => {
    switch (status) {
      case 'queued':
        return { color: 'orange', icon: <SyncOutlined />, text: 'Queued' };
      case 'running':
        return { color: 'blue', icon: <SyncOutlined spin />, text: 'Running' };
      case 'completed':
        return { color: 'green', icon: <CheckOutlined />, text: 'Completed' };
      case 'failed':
        return { color: 'red', icon: <CloseOutlined />, text: 'Failed' };
      default:
        return { color: 'default', icon: <SyncOutlined />, text: status };
    }
  };

  return (
    <PageContainer
      title="AI Test Generation"
      subTitle="Select AI model and generate comprehensive test cases using AI"
    >
      {/* Job Progress Banner */}
      {currentJob && (
        <Card style={{ marginBottom: 24 }}>
          <Row gutter={[16, 16]} align="middle">
            <Col flex="auto">
              <Space direction="vertical" size="small">
                <div>
                  <Space>
                    <RobotOutlined style={{ fontSize: '16px' }} />
                    <Text strong>AI Generation Job: {currentJob.id}</Text>
                    <Tag 
                      color={getJobStatusDisplay(currentJob.status).color}
                      icon={getJobStatusDisplay(currentJob.status).icon}
                    >
                      {getJobStatusDisplay(currentJob.status).text}
                    </Tag>
                  </Space>
                </div>
                <div>
                  <Text type="secondary">Model: {currentJob.modelName}</Text>
                  <Divider type="vertical" />
                  <Text type="secondary">Stories: {currentJob.totalStories}</Text>
                  {currentJob.status === 'running' && (
                    <>
                      <Divider type="vertical" />
                      <Text type="secondary">Progress: {currentJob.processedStories}/{currentJob.totalStories}</Text>
                    </>
                  )}
                  {currentJob.status === 'completed' && (
                    <>
                      <Divider type="vertical" />
                      <Text type="secondary">Success: {currentJob.successCount}</Text>
                      <Divider type="vertical" />
                      <Text type="secondary">Errors: {currentJob.errorCount}</Text>
                    </>
                  )}
                </div>
              </Space>
            </Col>
            <Col>
              {currentJob.status === 'running' && (
                <Progress 
                  type="circle" 
                  size={80}
                  percent={Math.round((currentJob.processedStories / currentJob.totalStories) * 100)}
                  status="active"
                />
              )}
              {(currentJob.status === 'completed' || currentJob.status === 'failed') && (
                <Button onClick={() => setCurrentJob(null)}>Dismiss</Button>
              )}
            </Col>
          </Row>
          {currentJob.error && (
            <Alert
              message="Job Error"
              description={currentJob.error}
              type="error"
              style={{ marginTop: 16 }}
            />
          )}
        </Card>
      )}
      
      {/* AI Model Selection */}
      <Card title="AI Model Selection" style={{ marginBottom: 24 }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} md={12} lg={8}>
            <Space direction="vertical" size="small" style={{ width: '100%' }}>
              <Text strong>Select AI Model</Text>
              <Select
                value={selectedModel}
                onChange={setSelectedModel}
                style={{ width: '100%' }}
                placeholder="Choose AI model for test generation"
              >
                {availableModels.map(model => (
                  <Option key={model.id} value={model.id}>
                    <Space>
                      <Tag color={model.provider === 'default' ? 'blue' : model.provider === 'openai' ? 'green' : model.provider === 'anthropic' ? 'orange' : 'purple'}>
                        {model.provider.toUpperCase()}
                      </Tag>
                      {model.name}
                    </Space>
                  </Option>
                ))}
              </Select>
              {selectedModel && availableModels.find(m => m.id === selectedModel) && (
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  {availableModels.find(m => m.id === selectedModel)?.description}
                </Text>
              )}
            </Space>
          </Col>
          <Col xs={24} md={12} lg={16}>
            <div style={{ 
              background: 'linear-gradient(135deg, #f0f8ff 0%, #e6f3ff 100%)',
              border: '1px solid #91caff',
              borderRadius: '8px',
              padding: '12px 16px'
            }}>
              <Space direction="vertical" size="small">
                <Text strong style={{ color: '#1890ff' }}>💡 Model Selection Tips</Text>
                <Text style={{ fontSize: '13px', color: '#595959' }}>
                  Default uses your tenant's preferred model. OpenAI/Anthropic require API keys. Local models run on your infrastructure.
                </Text>
              </Space>
            </div>
          </Col>
        </Row>
      </Card>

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
                disabled={!selectedModel}
              >
                Generate All Test Cases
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
                    style={{
                      height: '520px',
                      display: 'flex',
                      flexDirection: 'column',
                      borderRadius: '12px',
                      boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
                      border: '1px solid #e8e8e8'
                    }}
                    bodyStyle={{
                      flex: 1,
                      display: 'flex',
                      flexDirection: 'column',
                      padding: '16px'
                    }}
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
                        disabled={!selectedModel || availableModels.length === 0}
                        onClick={() => handleGenerateForStory(story.id)}
                      >
                        Generate Test Cases
                      </Button>
                    ]}
                  >
                    {/* Card Header */}
                    <div style={{ 
                      display: 'flex', 
                      justifyContent: 'space-between', 
                      alignItems: 'flex-start',
                      marginBottom: '8px'
                    }}>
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
                      <div style={{
                        display: 'flex',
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
                    
                    {/* Project Name with Sprint & Release Badges */}
                    <div style={{ marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                      <Text type="secondary" style={{ fontSize: '11px' }}>
                        <FileTextOutlined /> {selectedProjectName || 'Project'}
                      </Text>
                      <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                        <Badge
                          count={story.sprint || 'N/A'}
                          style={{ backgroundColor: '#52c41a', fontSize: '8px' }}
                        />
                        <Badge
                          count={story.release || 'N/A'}
                          style={{ backgroundColor: '#722ed1', fontSize: '8px' }}
                        />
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
                            <ExperimentOutlined style={{ color: '#1890ff' }} />
                            <Text style={{ fontSize: '12px' }}>
                              {story.testCasesCount || 0} test cases
                            </Text>
                          </Space>
                        </div>
                        
                        {/* Created Date */}
                        <div>
                          <Text type="secondary" style={{ fontSize: '11px' }}>
                            Created: {new Date(story.createdAt || story.created_at || Date.now()).toLocaleDateString()}
                          </Text>
                        </div>
                      </div>
                    </div>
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
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <Badge 
              count={selectedStory?.id} 
              style={{ backgroundColor: '#1890ff' }}
            />
            <Text strong style={{ fontSize: '16px' }}>User Story Details</Text>
            {selectedStory && (
              <div style={{ marginLeft: 'auto' }}>
                <Space>
                  <Tag 
                    color={getStatusColor(selectedStory.status)}
                    style={{ borderRadius: '12px' }}
                  >
                    {selectedStory.status.replace('_', ' ').toUpperCase()}
                  </Tag>
                  <Tag 
                    color={getPriorityColor(selectedStory.priority)}
                    style={{ borderRadius: '12px' }}
                  >
                    {selectedStory.priority.toUpperCase()}
                  </Tag>
                </Space>
              </div>
            )}
          </div>
        }
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        width={900}
        footer={[
          <Button key="cancel" onClick={() => setModalVisible(false)}>
            Cancel
          </Button>,
          <Button
            key="generate"
            type="primary"
            icon={<ExperimentOutlined />}
            loading={generatingFromModal}
            disabled={!selectedModel}
            onClick={handleGenerateFromModal}
          >
            Generate Test Cases
          </Button>
        ]}
      >
        {selectedStory && (
          <div style={{ padding: '8px 0' }}>
            {/* Story Title */}
            <div style={{ marginBottom: '20px' }}>
              <Typography.Title level={4} style={{ marginTop: 0, marginBottom: 8, color: '#1890ff' }}>
                {selectedStory.title}
              </Typography.Title>
            </div>

            {/* Story Metadata */}
            <Row gutter={[24, 12]} style={{ marginBottom: '20px' }}>
              <Col span={6}>
                <Text strong>Sprint:</Text>
                <div><Text>{selectedStory.sprint}</Text></div>
              </Col>
              <Col span={6}>
                <Text strong>Release:</Text>
                <div><Text>{selectedStory.release}</Text></div>
              </Col>
              <Col span={6}>
                <Text strong>Priority:</Text>
                <div><Tag color={getPriorityColor(selectedStory.priority)} style={{ borderRadius: '12px' }}>{selectedStory.priority.toUpperCase()}</Tag></div>
              </Col>
              <Col span={6}>
                <Text strong>Status:</Text>
                <div><Tag color={getStatusColor(selectedStory.status)} style={{ borderRadius: '12px' }}>{selectedStory.status.replace('_', ' ').toUpperCase()}</Tag></div>
              </Col>
            </Row>

            <Divider />

            {/* Story Description - Enhanced */}
            <div style={{ marginBottom: '20px' }}>
              <Typography.Title level={5} style={{ marginBottom: '12px' }}>Description</Typography.Title>
              <div style={{
                padding: '16px',
                background: '#fafafa',
                borderRadius: '8px',
                border: '1px solid #f0f0f0',
                minHeight: '200px',
                maxHeight: '300px',
                overflow: 'auto'
              }}>
                <Paragraph style={{ 
                  margin: 0, 
                  fontSize: '14px', 
                  lineHeight: '1.6',
                  whiteSpace: 'pre-wrap'
                }}>
                  {selectedStory.description}
                </Paragraph>
              </div>
            </div>

            {/* AI Memory Context */}
            <AIMemoryContextCard 
              storyId={selectedStory.id} 
              projectId={selectedStory.projectId} 
            />
          </div>
        )}
      </Modal>
    </PageContainer>
  );
};

export default GenerateTestCasesPage;