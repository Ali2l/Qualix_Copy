import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Typography,
  Button,
  Badge,
  Spin,
  message,
  Modal,
  Select,
  Divider,
  Tag,
  Alert
} from 'antd';
import {
  EyeOutlined,
  CheckOutlined,
  CloseOutlined,
  QuestionCircleOutlined,
  RobotOutlined,
  BulbOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useRoleAccess } from '../hooks/useRoleAccess';
import { projectMemoryService, ProjectSummary } from '../services/projectMemoryService';
import { apiClient } from '../services/api';

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;

interface Project {
  id: string;
  name: string;
  description: string;
  status: string;
}

interface Tenant {
  id: string;
  name: string;
  slug: string;
  status: string;
}

const ProjectSummariesPage: React.FC = () => {
  const navigate = useNavigate();
  const { isSuperAdmin, hasMinimumRole } = useRoleAccess();
  
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [selectedTenant, setSelectedTenant] = useState<string>('');
  const [projects, setProjects] = useState<Project[]>([]);
  const [summaries, setSummaries] = useState<Record<string, ProjectSummary>>({});
  const [loading, setLoading] = useState(true);
  const [loadingProjects, setLoadingProjects] = useState(false);
  const [selectedSummary, setSelectedSummary] = useState<ProjectSummary | null>(null);
  const [modalVisible, setModalVisible] = useState(false);
  const [generating, setGenerating] = useState<Record<string, boolean>>({});
  const [modelSelectionModal, setModelSelectionModal] = useState<{
    visible: boolean;
    projectId: string | null;
  }>({ visible: false, projectId: null });
  const [availableModels, setAvailableModels] = useState<Array<{
    id: string;
    name: string;
    provider: string;
    description: string;
  }>>([]);
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [loadingModels, setLoadingModels] = useState(false);

  // Check if user can access project summaries (qa_engineer and above)
  const canViewProjects = hasMinimumRole('qa_engineer');
  
  // Check if user can manage summaries (project_manager and above)
  const canManage = hasMinimumRole('project_manager');
  
  // Check if user can approve summaries (project_manager and above)
  const canApprove = hasMinimumRole('project_manager');

  // Redirect unauthorized users
  useEffect(() => {
    if (!canViewProjects) {
      navigate('/dashboard');
      return;
    }
    
    // Auto-load for non-superadmin
    if (!isSuperAdmin()) {
      // Get tenant from user context or default
      const userTenantSlug = 'superadmin'; // TODO: Get from auth context
      setSelectedTenant(userTenantSlug);
    } else {
      loadTenants();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canViewProjects, navigate]);

  useEffect(() => {
    if (selectedTenant) {
      loadProjectsForTenant(selectedTenant);
    }
  }, [selectedTenant]);

  const loadTenants = async () => {
    try {
      setLoading(true);
      const response = await apiClient.get<{tenants: Tenant[]}>('/api/v1/admin/dashboard/tenants');
      setTenants(response.data.tenants || []);
    } catch (error) {
      console.error('Failed to load tenants:', error);
      message.error('Failed to load tenants');
    } finally {
      setLoading(false);
    }
  };

  const loadProjectsForTenant = async (tenantSlug: string) => {
    try {
      setLoadingProjects(true);
      // Load projects for specific tenant using admin dashboard endpoint
      const response = await apiClient.get<{projects: Project[]}>(`/api/v1/admin/dashboard/projects?tenant_slug=${tenantSlug}`);
      // Filter out "All Projects" option which shouldn't be displayed as a project
      const validProjects = (response.data.projects || []).filter(p => p.id !== 'all' && p.name !== 'All Projects');
      setProjects(validProjects);

      // Load summaries for each project (only for valid projects)
      const summariesData: Record<string, ProjectSummary> = {};
      
      for (const project of validProjects) {
        try {
          const summary = await projectMemoryService.getProjectSummary(project.id);
          summariesData[project.id] = summary;
        } catch (error: any) {
          // Summary doesn't exist yet - that's ok (404 is expected)
          if (error?.response?.status !== 404) {
            console.error(`Error loading summary for project ${project.id}:`, error);
          }
        }
      }
      
      setSummaries(summariesData);
    } catch (error) {
      console.error('Failed to load projects:', error);
      message.error('Failed to load projects for tenant');
    } finally {
      setLoadingProjects(false);
    }
  };

  const handleGenerateSummary = async (projectId: string, model?: string) => {
    try {
      setGenerating(prev => ({ ...prev, [projectId]: true }));
      
      await projectMemoryService.generateProjectSummary(projectId, model);
      
      message.success('Project summary generation started');
      
      // Reload summaries after a brief delay
      setTimeout(() => {
        loadProjectsForTenant(selectedTenant);
      }, 2000);
      
    } catch (error) {
      console.error('Failed to generate summary:', error);
      message.error('Failed to generate project summary');
    } finally {
      setGenerating(prev => ({ ...prev, [projectId]: false }));
    }
  };

  const handleOpenModelSelection = async (projectId: string) => {
    setModelSelectionModal({ visible: true, projectId });
    
    // Load available models
    if (availableModels.length === 0) {
      setLoadingModels(true);
      try {
        const response = await apiClient.get<Array<{
          id: string;
          name: string;
          provider: string;
          description: string;
        }>>('/api/v1/generation/models');
        setAvailableModels(response.data || []);
        if (response.data && response.data.length > 0) {
          setSelectedModel(response.data[0].id);
        }
      } catch (error) {
        console.error('Failed to load models:', error);
        message.error('Failed to load available AI models');
      } finally {
        setLoadingModels(false);
      }
    } else if (selectedModel === '' && availableModels.length > 0) {
      setSelectedModel(availableModels[0].id);
    }
  };

  const handleConfirmModelSelection = async () => {
    if (!modelSelectionModal.projectId || !selectedModel) {
      message.warning('Please select a model');
      return;
    }
    
    setModelSelectionModal({ visible: false, projectId: null });
    await handleGenerateSummary(modelSelectionModal.projectId, selectedModel);
  };

  const handleViewSummary = (summary: ProjectSummary) => {
    setSelectedSummary(summary);
    setModalVisible(true);
  };

  const handleApproveSummary = async (summary: ProjectSummary, status: 'approved' | 'rejected') => {
    try {
      await projectMemoryService.updateSummaryStatus(
        summary.project_id,
        status
      );
      
      message.success(
        status === 'approved' ? 'Summary approved successfully' : 'Summary rejected successfully'
      );
      
      setModalVisible(false);
      
      // Reload projects to show new summary
      if (selectedTenant) {
        loadProjectsForTenant(selectedTenant);
      }
    } catch (error) {
      console.error('Failed to update summary status:', error);
      message.error('Failed to update summary status');
    }
  };

  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'approved': return 'green';
      case 'rejected': return 'red';
      case 'pending_review': return 'orange';
      case 'draft': return 'blue';
      default: return 'gray';
    }
  };

  const getQuestionCategoryIcon = (category: string) => {
    switch (category) {
      case 'requirements': return <QuestionCircleOutlined style={{ color: '#1890ff' }} />;
      case 'technical': return <BulbOutlined style={{ color: '#52c41a' }} />;
      case 'edge_cases': return <ExclamationCircleOutlined style={{ color: '#faad14' }} />;
      default: return <QuestionCircleOutlined />;
    }
  };

  const renderSummaryCard = (project: Project) => {
    const summary = summaries[project.id];
    const isGenerating = generating[project.id];

    return (
      <Col xs={24} sm={12} lg={8} key={project.id}>
        <Card
          className="project-summary-card"
          style={{ 
            height: '100%',
            borderRadius: '12px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
            display: 'flex',
            flexDirection: 'column'
          }}
          bodyStyle={{ 
            flex: 1, 
            display: 'flex', 
            flexDirection: 'column',
            padding: '16px'
          }}
        >
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
              <Title level={4} style={{ margin: 0, flex: 1 }}>
                {project.name}
              </Title>
              {summary && (
                <Badge
                  color={getStatusColor(summary.status)}
                  text={summary.status.replace('_', ' ').toUpperCase()}
                  style={{ marginLeft: '8px' }}
                />
              )}
            </div>

            {summary ? (
              <>
                <Paragraph
                  ellipsis={{ rows: 3, expandable: false }}
                  style={{ color: '#666', marginBottom: '12px' }}
                >
                  {summary.overview}
                </Paragraph>

                <div style={{ marginBottom: '12px' }}>
                  <Text strong>Key Features:</Text>
                  <div style={{ 
                    marginTop: '4px',
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: '4px',
                    maxWidth: '100%',
                    overflow: 'hidden'
                  }}>
                    {summary.key_features.slice(0, 3).map((feature, index) => (
                      <Tag 
                        key={index} 
                        color="blue" 
                        style={{ 
                          marginBottom: '0',
                          maxWidth: '100%',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap'
                        }}
                      >
                        {feature}
                      </Tag>
                    ))}
                    {summary.key_features.length > 3 && (
                      <Tag 
                        color="default"
                        style={{
                          marginBottom: '0',
                          whiteSpace: 'nowrap'
                        }}
                      >
                        +{summary.key_features.length - 3} more
                      </Tag>
                    )}
                  </div>
                </div>

                {summary.open_questions.length > 0 && (
                  <div style={{ marginBottom: '12px' }}>
                    <Text strong style={{ color: '#faad14' }}>
                      <QuestionCircleOutlined /> {summary.open_questions.length} Open Questions
                    </Text>
                  </div>
                )}

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '12px', color: '#999' }}>
                  <span>
                    <RobotOutlined /> AI Confidence: {Math.round(summary.confidence_score * 100)}%
                  </span>
                  <span>
                    v{summary.version}
                  </span>
                </div>
              </>
            ) : (
              <div style={{ textAlign: 'center', color: '#999', padding: '40px 0', flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
                <RobotOutlined style={{ fontSize: '32px', marginBottom: '12px', opacity: 0.5 }} />
                <div>No AI summary generated yet</div>
                <div style={{ fontSize: '12px', marginTop: '4px' }}>
                  Generate one to get insights about this project
                </div>
              </div>
            )}
          </div>
          
          {/* Card Actions - Always at bottom */}
          <div style={{ 
            borderTop: '1px solid #f0f0f0', 
            marginTop: '16px', 
            paddingTop: '12px',
            display: 'flex',
            justifyContent: 'center',
            gap: '8px'
          }}>
            {summary ? (
              <>
                <Button
                  type="default"
                  icon={<EyeOutlined />}
                  onClick={() => handleViewSummary(summary)}
                  style={{ borderRadius: '6px' }}
                >
                  View Details
                </Button>
                {canManage && (
                  <Button
                    type="default"
                    icon={<RobotOutlined />}
                    loading={isGenerating}
                    onClick={() => handleOpenModelSelection(project.id)}
                    style={{ borderRadius: '6px' }}
                  >
                    Regenerate
                  </Button>
                )}
              </>
            ) : (
              canManage && (
                <Button
                  type="primary"
                  icon={<RobotOutlined />}
                  loading={isGenerating}
                  onClick={() => handleOpenModelSelection(project.id)}
                  style={{ borderRadius: '6px' }}
                >
                  Generate Summary
                </Button>
              )
            )}
          </div>
        </Card>
      </Col>
    );
  };

  const renderSummaryModal = () => {
    if (!selectedSummary) return null;

    return (
      <Modal
        title={
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span>{selectedSummary.title}</span>
            <Badge
              color={getStatusColor(selectedSummary.status)}
              text={selectedSummary.status.replace('_', ' ').toUpperCase()}
            />
          </div>
        }
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        width={800}
        footer={
          canApprove && selectedSummary.status !== 'approved' ? [
            <Button key="cancel" onClick={() => setModalVisible(false)}>
              Close
            </Button>,
            <Button
              key="reject"
              danger
              icon={<CloseOutlined />}
              onClick={() => handleApproveSummary(selectedSummary, 'rejected')}
            >
              Reject
            </Button>,
            <Button
              key="approve"
              type="primary"
              icon={<CheckOutlined />}
              onClick={() => handleApproveSummary(selectedSummary, 'approved')}
            >
              Approve
            </Button>
          ] : [
            <Button key="close" onClick={() => setModalVisible(false)}>
              Close
            </Button>
          ]
        }
      >
        <div style={{ maxHeight: '70vh', overflowY: 'auto' }}>
          {/* Overview Section */}
          <div style={{ marginBottom: '24px' }}>
            <Title level={5}>Project Overview</Title>
            <Paragraph>{selectedSummary.overview}</Paragraph>
          </div>

          {/* Key Features */}
          <div style={{ marginBottom: '24px' }}>
            <Title level={5}>Key Features</Title>
            <div>
              {selectedSummary.key_features.map((feature, index) => (
                <Tag key={index} color="blue" style={{ marginBottom: '8px' }}>
                  {feature}
                </Tag>
              ))}
            </div>
          </div>

          {/* Business Context */}
          {selectedSummary.business_context && (
            <div style={{ marginBottom: '24px' }}>
              <Title level={5}>Business Context</Title>
              <Paragraph>{selectedSummary.business_context}</Paragraph>
            </div>
          )}

          {/* Technical Details */}
          {Object.keys(selectedSummary.technical_details).length > 0 && (
            <div style={{ marginBottom: '24px' }}>
              <Title level={5}>Technical Details</Title>
              {Object.entries(selectedSummary.technical_details).map(([key, value]) => (
                <div key={key} style={{ marginBottom: '8px' }}>
                  <Text strong>{key}:</Text> <Text>{value}</Text>
                </div>
              ))}
            </div>
          )}

          {/* Open Questions */}
          {selectedSummary.open_questions.length > 0 && (
            <div style={{ marginBottom: '24px' }}>
              <Title level={5}>Open Questions</Title>
              <Alert
                message="These questions need review and clarification"
                type="warning"
                style={{ marginBottom: '16px' }}
              />
              
              {['requirements', 'technical', 'edge_cases'].map(category => {
                const categoryQuestions = selectedSummary.open_questions.filter(q => q.category === category);
                if (categoryQuestions.length === 0) return null;

                return (
                  <div key={category} style={{ marginBottom: '16px' }}>
                    <Title level={5} style={{ textTransform: 'capitalize', color: '#1890ff' }}>
                      {getQuestionCategoryIcon(category)} {category.replace('_', ' ')} Questions
                    </Title>
                    {categoryQuestions.map((question, index) => (
                      <div key={index} style={{ marginBottom: '12px', paddingLeft: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'flex-start' }}>
                          <Tag color={question.priority === 'high' ? 'red' : question.priority === 'medium' ? 'orange' : 'green'}>
                            {question.priority}
                          </Tag>
                          <Text style={{ flex: 1, marginLeft: '8px' }}>
                            {question.question}
                          </Text>
                        </div>
                      </div>
                    ))}
                  </div>
                );
              })}
            </div>
          )}

          {/* PM Notes Section - REMOVED */}

          {/* Metadata */}
          <Divider />
          <div style={{ fontSize: '12px', color: '#999' }}>
            <Row gutter={16}>
              <Col span={12}>
                <div>AI Confidence: {Math.round(selectedSummary.confidence_score * 100)}%</div>
                <div>Generated from {selectedSummary.generated_from_stories.length} stories</div>
              </Col>
              <Col span={12}>
                <div>Version: {selectedSummary.version}</div>
                <div>Last Updated: {new Date(selectedSummary.last_updated).toLocaleDateString()}</div>
              </Col>
            </Row>
          </div>
        </div>
      </Modal>
    );
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px 0' }}>
        <Spin size="large" />
        <div style={{ marginTop: '16px' }}>Loading project summaries...</div>
      </div>
    );
  }

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px' }}>
        <Title level={2}>
          <RobotOutlined style={{ marginRight: '12px', color: '#1890ff' }} />
          Projects
        </Title>
        <Paragraph style={{ fontSize: '16px', color: '#666' }}>
          Manage and oversee your QA projects with AI-powered insights and comprehensive summaries.
        </Paragraph>
      </div>

      {/* Tenant Selection Dropdown - Only for Super Admin */}
      {isSuperAdmin() && (
        <div style={{ marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <Text strong style={{ fontSize: '16px', color: '#595959', whiteSpace: 'nowrap' }}>
            Select Tenant:
          </Text>
          <Select
            placeholder="Choose a tenant to view their projects"
            style={{ 
              minWidth: '280px', 
              maxWidth: '400px',
              borderRadius: '8px'
            }}
            size="large"
            value={selectedTenant}
            onChange={setSelectedTenant}
            loading={loading}
            showSearch
            optionFilterProp="children"
          >
            {tenants.map(tenant => (
              <Option key={tenant.slug} value={tenant.slug}>
                <span style={{ fontWeight: 500 }}>{tenant.name}</span>
                <span style={{ color: '#8c8c8c', marginLeft: '8px' }}>({tenant.slug})</span>
              </Option>
            ))}
          </Select>
        </div>
      )}

      {/* Projects Display */}
      {selectedTenant && (
        <>
          <div style={{ marginBottom: '16px' }}>
            <Title level={3}>Projects for {tenants.find(t => t.slug === selectedTenant)?.name}</Title>
            {loadingProjects && <Spin style={{ marginLeft: '12px' }} />}
          </div>

          <Row gutter={[16, 16]}>
            {projects.map(project => renderSummaryCard(project))}
          </Row>

          {projects.length === 0 && !loadingProjects && (
            <div style={{ textAlign: 'center', padding: '100px 0', color: '#999' }}>
              <RobotOutlined style={{ fontSize: '64px', opacity: 0.3, marginBottom: '16px' }} />
              <Title level={4} style={{ color: '#999' }}>No Projects Found</Title>
              <Paragraph>This tenant doesn't have any projects yet. Create your first project to get started with Qualix.</Paragraph>
            </div>
          )}
        </>
      )}

      {!selectedTenant && isSuperAdmin() && (
        <div style={{ textAlign: 'center', padding: '100px 0', color: '#999' }}>
          <RobotOutlined style={{ fontSize: '64px', opacity: 0.3, marginBottom: '16px' }} />
          <Title level={4} style={{ color: '#999' }}>Select a Tenant</Title>
          <Paragraph>Choose a tenant from the dropdown above to view and manage their projects.</Paragraph>
        </div>
      )}

      {renderSummaryModal()}

      {/* Model Selection Modal */}
      <Modal
        title="Select AI Model for Summary Generation"
        open={modelSelectionModal.visible}
        onCancel={() => setModelSelectionModal({ visible: false, projectId: null })}
        onOk={handleConfirmModelSelection}
        okText="Generate"
        cancelText="Cancel"
        okButtonProps={{ disabled: !selectedModel }}
      >
        <div style={{ marginBottom: '16px' }}>
          <Text>Choose an AI model to generate the project summary:</Text>
        </div>
        
        {loadingModels ? (
          <Spin tip="Loading available models..." />
        ) : availableModels.length > 0 ? (
          <Select
            style={{ width: '100%' }}
            placeholder="Select an AI model"
            value={selectedModel}
            onChange={setSelectedModel}
            size="large"
          >
            {availableModels.map(model => (
              <Option key={model.id} value={model.id}>
                <div style={{ display: 'flex', flexDirection: 'column' }}>
                  <Text strong>{model.name}</Text>
                  <Text type="secondary" style={{ fontSize: '12px' }}>
                    {model.description}
                  </Text>
                </div>
              </Option>
            ))}
          </Select>
        ) : (
          <Alert
            message="No Models Available"
            description="No AI models are currently available. Please ensure Ollama is running and models are installed."
            type="warning"
            showIcon
          />
        )}
      </Modal>
    </div>
  );
};

export default ProjectSummariesPage;
