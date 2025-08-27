import React, { useState, useEffect } from 'react';
import { Card, Form, Input, Button, Switch, Alert, Space, Typography, Tag, message, Modal, Progress, List } from 'antd';
import { GithubOutlined, BugOutlined, BranchesOutlined, CalendarOutlined, BookOutlined, SettingOutlined, SyncOutlined, CheckCircleOutlined, ExclamationCircleOutlined } from '@ant-design/icons';
import { jiraService, JIRAConfigRequest, JIRAComprehensiveSyncResults } from '../../services/jiraService';
import { gitlabService, GitLabConfigRequest, GitLabComprehensiveSyncResults } from '../../services/gitlabService';

const { Title, Text } = Typography;

interface DevTool {
  name: string;
  enabled: boolean;
  apiKey?: string;
  email?: string;
  baseUrl?: string;
  organization?: string;
  status: 'connected' | 'disconnected' | 'error';
}

const DevToolsPage: React.FC = () => {
  const [tools, setTools] = useState<Record<string, DevTool>>({
    github: { 
      name: 'GitHub', 
      enabled: false, 
      apiKey: '', 
      organization: '',
      status: 'disconnected'
    },
    gitlab: { 
      name: 'GitLab', 
      enabled: false, 
      apiKey: '', 
      baseUrl: 'https://gitlab.com',
      status: 'disconnected'
    },
    jira: { 
      name: 'Jira', 
      enabled: false, 
      apiKey: '', 
      email: '',
      baseUrl: 'https://yourcompany.atlassian.net',
      status: 'disconnected'
    },
    azuredevops: { 
      name: 'Azure DevOps', 
      enabled: false, 
      apiKey: '', 
      organization: '',
      status: 'disconnected'
    },
    asana: { 
      name: 'Asana', 
      enabled: false, 
      apiKey: '',
      status: 'disconnected'
    },
    notion: { 
      name: 'Notion', 
      enabled: false, 
      apiKey: '',
      status: 'disconnected'
    }
  });

  const [loading, setLoading] = useState<Record<string, boolean>>({});
  const [jiraForm] = Form.useForm();
  const [gitlabForm] = Form.useForm();
  const [hasExistingJiraToken, setHasExistingJiraToken] = useState(false);
  const [hasExistingGitLabToken, setHasExistingGitLabToken] = useState(false);
  const [currentJiraToken, setCurrentJiraToken] = useState<string>('');
  const [currentGitLabToken, setCurrentGitLabToken] = useState<string>('');
  const [syncModalVisible, setSyncModalVisible] = useState(false);
  const [activeSyncTool, setActiveSyncTool] = useState<string>('');
  const [syncProgress, setSyncProgress] = useState({
    isRunning: false,
    currentPhase: '',
    completedPhases: [] as string[],
    totalPhases: 5,
    progress: 0,
    results: {} as any,
    errors: [] as string[]
  });

  // Type guard to check if results are comprehensive sync results
  const isComprehensiveSyncResults = (results: any): results is JIRAComprehensiveSyncResults | GitLabComprehensiveSyncResults => {
    return results && typeof results === 'object' && 
           'phases_completed' in results && 
           'overall_status' in results;
  };

  // Load existing configurations on component mount
  useEffect(() => {
    const loadConfigs = async () => {
      // Load JIRA config
      try {
        const jiraResult = await jiraService.getConfig();
        if (jiraResult.success && jiraResult.config) {
          const isEnabled = jiraResult.config?.enabled || false;
          const hasToken = jiraResult.config?.has_token || false;
          
          setHasExistingJiraToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            jira: {
              ...prev.jira,
              enabled: isEnabled,
              baseUrl: jiraResult.config?.base_url || prev.jira.baseUrl,
              email: jiraResult.config?.email || prev.jira.email,
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          jiraForm.setFieldsValue({
            baseUrl: jiraResult.config?.base_url,
            email: jiraResult.config?.email,
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading JIRA config:', error);
      }

      // Load GitLab config
      try {
        const gitlabResult = await gitlabService.getConfig();
        if (gitlabResult.success && gitlabResult.config) {
          const isEnabled = gitlabResult.config?.enabled || false;
          const hasToken = gitlabResult.config?.has_token || false;
          
          setHasExistingGitLabToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            gitlab: {
              ...prev.gitlab,
              enabled: isEnabled,
              baseUrl: gitlabResult.config?.base_url || prev.gitlab.baseUrl,
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          gitlabForm.setFieldsValue({
            baseUrl: gitlabResult.config?.base_url,
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading GitLab config:', error);
      }
    };
    
    loadConfigs();
  }, [jiraForm, gitlabForm, setHasExistingJiraToken, setHasExistingGitLabToken]);

  const handleToolUpdate = async (toolId: string, values: Partial<DevTool>) => {
    if (toolId === 'jira') {
      // Handle JIRA toggle
      if (values.enabled === false) {
        // Disable JIRA integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await jiraService.disableIntegration();
          if (result.success) {
            message.success('JIRA integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable JIRA integration');
          }
        } catch (error) {
          message.error('Failed to disable JIRA integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }

    if (toolId === 'gitlab') {
      // Handle GitLab toggle
      if (values.enabled === false) {
        // Disable GitLab integration
        setLoading({ ...loading, [toolId]: true });
        try {
          const result = await gitlabService.disableIntegration();
          if (result.success) {
            message.success('GitLab integration disabled successfully');
            setTools({
              ...tools,
              [toolId]: { ...tools[toolId], ...values, status: 'disconnected' }
            });
          } else {
            message.error(result.message || 'Failed to disable GitLab integration');
          }
        } catch (error) {
          message.error('Failed to disable GitLab integration');
        } finally {
          setLoading({ ...loading, [toolId]: false });
        }
        return;
      }
    }
    
    setTools({
      ...tools,
      [toolId]: { ...tools[toolId], ...values }
    });
  };

  const testConnection = async (toolId: string) => {
    if (toolId === 'jira') {
      const values = await jiraForm.validateFields();
      if (!values.baseUrl || !values.email) {
        message.error('Please fill in Base URL and Email');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingJiraToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingJiraToken) {
        message.error('Please enter your JIRA API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: JIRAConfigRequest = {
          base_url: values.baseUrl,
          email: values.email,
          api_token: needsNewToken ? values.apiKey : currentJiraToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentJiraToken(values.apiKey);
        }
        
        const result = await jiraService.testConnection(config);
        
        if (result.success) {
          message.success(`JIRA connection successful! Welcome ${result.config?.user_name || result.config?.user_email}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'JIRA connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test JIRA connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'gitlab') {
      const values = await gitlabForm.validateFields();
      if (!values.baseUrl) {
        message.error('Please fill in Base URL');
        return;
      }

      // Check if we need a new API token
      const needsNewToken = !hasExistingGitLabToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
      if (!needsNewToken && !hasExistingGitLabToken) {
        message.error('Please enter your GitLab API token');
        return;
      }

      setLoading({ ...loading, [toolId]: true });
      
      try {
        const config: GitLabConfigRequest = {
          base_url: values.baseUrl,
          api_token: needsNewToken ? values.apiKey : currentGitLabToken
        };
        
        // Store the current token for future use
        if (needsNewToken) {
          setCurrentGitLabToken(values.apiKey);
        }
        
        const result = await gitlabService.testConnection(config);
        
        if (result.success) {
          message.success(`GitLab connection successful! Welcome ${result.config?.user_name || result.config?.user_email}`);
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'connected' }
          });
        } else {
          message.error(result.message || 'GitLab connection failed');
          setTools({
            ...tools,
            [toolId]: { ...tools[toolId], status: 'error' }
          });
        }
      } catch (error) {
        message.error('Failed to test GitLab connection');
        setTools({
          ...tools,
          [toolId]: { ...tools[toolId], status: 'error' }
        });
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }
    
    // Mock for other tools
    setLoading({ ...loading, [toolId]: true });
    await new Promise(resolve => setTimeout(resolve, 2000));
    const success = Math.random() > 0.3;
    const status = success ? 'connected' : 'error';
    setTools({
      ...tools,
      [toolId]: { ...tools[toolId], status }
    });
    setLoading({ ...loading, [toolId]: false });
  };

  const saveConfiguration = async (toolId: string) => {
    if (toolId === 'jira') {
      try {
        const values = await jiraForm.validateFields();
        if (!values.baseUrl || !values.email) {
          message.error('Please fill in Base URL and Email');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingJiraToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingJiraToken) {
          message.error('Please enter your JIRA API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: JIRAConfigRequest = {
          base_url: values.baseUrl,
          email: values.email,
          api_token: needsNewToken ? values.apiKey : currentJiraToken
        };
        
        const result = await jiraService.saveConfig(config);
        
        if (result.success) {
          message.success('JIRA configuration saved successfully!');
          setHasExistingJiraToken(true);
          setCurrentJiraToken(config.api_token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              email: values.email,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          jiraForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save JIRA configuration');
        }
      } catch (error) {
        message.error('Error saving JIRA configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }

    if (toolId === 'gitlab') {
      try {
        const values = await gitlabForm.validateFields();
        if (!values.baseUrl) {
          message.error('Please fill in Base URL');
          return;
        }
        
        // Check if we need to use a new token or existing one
        const needsNewToken = !hasExistingGitLabToken || (values.apiKey && values.apiKey !== '••••••••••••••••');
        if (!needsNewToken && !hasExistingGitLabToken) {
          message.error('Please enter your GitLab API token');
          return;
        }
        
        setLoading({ ...loading, [toolId]: true });
        
        const config: GitLabConfigRequest = {
          base_url: values.baseUrl,
          api_token: needsNewToken ? values.apiKey : currentGitLabToken
        };
        
        const result = await gitlabService.saveConfig(config);
        
        if (result.success) {
          message.success('GitLab configuration saved successfully!');
          setHasExistingGitLabToken(true);
          setCurrentGitLabToken(config.api_token);
          
          setTools({
            ...tools,
            [toolId]: { 
              ...tools[toolId], 
              status: 'connected',
              enabled: true,
              baseUrl: values.baseUrl,
              apiKey: '••••••••••••••••'
            }
          });
          
          // Update form to show masked token
          gitlabForm.setFieldValue('apiKey', '••••••••••••••••');
        } else {
          message.error(result.message || 'Failed to save GitLab configuration');
        }
      } catch (error) {
        message.error('Error saving GitLab configuration: ' + (error as any)?.message || 'Unknown error');
      } finally {
        setLoading({ ...loading, [toolId]: false });
      }
      return;
    }
    
    message.info('Configuration saved for ' + tools[toolId].name);
  };

  const handleSyncStart = async (toolId: string = 'jira') => {
    setSyncModalVisible(true);
    setActiveSyncTool(toolId);
    
    // Initialize progress state with different total phases based on tool
    const totalPhases = toolId === 'jira' ? 5 : 3; // JIRA has more phases than GitLab
    setSyncProgress({
      isRunning: true,
      currentPhase: 'Starting sync...',
      completedPhases: [],
      totalPhases,
      progress: 0,
      results: {},
      errors: []
    });

    try {
      const result = toolId === 'gitlab' ? await gitlabService.syncAll() : await jiraService.syncAll();
      
      if (result.success && result.results) {
        if (isComprehensiveSyncResults(result.results)) {
          const completedPhases = result.results.phases_completed || [];
          const progress = (completedPhases.length / totalPhases) * 100;
          
          setSyncProgress({
            isRunning: false,
            currentPhase: `Sync ${result.results.overall_status || 'completed'}`,
            completedPhases,
            totalPhases,
            progress,
            results: result.results,
            errors: result.results.phases_failed || []
          });
          
          const phases = result.results.phases_completed || [];
          const status = result.results.overall_status;
          const toolName = toolId === 'gitlab' ? 'GitLab' : 'JIRA';
          
          if (phases.length > 0) {
            const failed = result.results.phases_failed || [];
            if (status === 'completed') {
              message.success(`${toolName} sync completed successfully! Synced: ${phases.join(', ')}`);
            } else if (status === 'partial_success') {
              message.warning(`${toolName} sync partially completed. Success: ${phases.join(', ')}. Failed: ${failed.join(', ')}`);
            }
          }
        } else {
          // Handle legacy sync results format
          setSyncProgress({
            isRunning: false,
            currentPhase: 'Sync completed',
            completedPhases: ['projects', 'issues'],
            totalPhases: 2,
            progress: 100,
            results: result.results || {},
            errors: []
          });
          message.success('JIRA sync completed successfully!');
        }
      } else {
        setSyncProgress(prev => ({
          ...prev,
          isRunning: false,
          currentPhase: 'Sync failed',
          errors: [result.message || 'Unknown error']
        }));
        message.error(`Failed to sync ${toolId === 'gitlab' ? 'GitLab' : 'JIRA'} information`);
      }
    } catch (error: any) {
      setSyncProgress(prev => ({
        ...prev,
        isRunning: false,
        currentPhase: 'Sync failed',
        errors: [error.message || 'Network error']
      }));
      message.error(`Failed to sync ${toolId === 'gitlab' ? 'GitLab' : 'JIRA'} information`);
    }
  };

  const closeSyncModal = () => {
    setSyncModalVisible(false);
    setSyncProgress({
      isRunning: false,
      currentPhase: '',
      completedPhases: [],
      totalPhases: 5,
      progress: 0,
      results: {},
      errors: []
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected': return 'success';
      case 'error': return 'error';
      default: return 'default';
    }
  };

  const getToolIcon = (toolId: string) => {
    const icons = {
      github: <GithubOutlined />,
      gitlab: <BranchesOutlined />,
      jira: <BugOutlined />,
      azuredevops: <BranchesOutlined />,
      asana: <CalendarOutlined />,
      notion: <BookOutlined />
    };
    return icons[toolId as keyof typeof icons] || <SettingOutlined />;
  };

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px' }}>
        <Title level={2}>
          <BranchesOutlined /> Development Tools Integration
        </Title>
        <Text type="secondary">
          Connect with your development and project management tools to sync test cases and requirements
        </Text>
      </div>

      <Alert
        message="Integration Benefits"
        description="Connect your dev tools to automatically sync user stories, track test coverage, and link test cases to development tickets."
        type="info"
        showIcon
        style={{ marginBottom: '24px' }}
      />

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '16px' }}>
        {Object.entries(tools).map(([toolId, tool]) => (
          <Card 
            key={toolId}
            title={
              <Space>
                {getToolIcon(toolId)}
                {tool.name}
                <Tag color={getStatusColor(tool.status)}>
                  {tool.status.toUpperCase()}
                </Tag>
              </Space>
            }
            extra={
              <Switch
                checked={tool.enabled}
                onChange={(enabled) => handleToolUpdate(toolId, { enabled })}
                loading={loading[toolId]}
              />
            }
          >
            {tool.enabled && (
              <>
                {toolId === 'jira' ? (
                  <div>
                    {/* Connection Status Indicator */}
                    {tool.status === 'connected' && (
                      <Alert
                        message="JIRA Integration Active"
                        description="Your JIRA integration is properly configured and working."
                        type="success"
                        showIcon
                        style={{ marginBottom: '16px' }}
                      />
                    )}
                    {tool.status === 'error' && (
                      <Alert
                        message="Connection Error"
                        description="There was an issue with your JIRA configuration. Please check your credentials."
                        type="error"
                        showIcon
                        style={{ marginBottom: '16px' }}
                      />
                    )}
                    
                    <Form form={jiraForm} layout="vertical">
                      <Form.Item 
                        label="Email" 
                        name="email"
                        rules={[{ required: true, type: 'email', message: 'Please enter a valid email' }]}
                      >
                        <Input
                          placeholder="your-email@company.com"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label="API Token" 
                        name="apiKey"
                        rules={[{ required: !hasExistingJiraToken, message: 'Please enter your JIRA API token' }]}
                        help={hasExistingJiraToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your JIRA API token"}
                      >
                        <Input.Password
                          placeholder={hasExistingJiraToken ? "Enter new token to update existing" : "Enter JIRA API token"}
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label="Base URL" 
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your JIRA base URL' }]}
                      >
                        <Input
                          placeholder="https://yourcompany.atlassian.net"
                        />
                      </Form.Item>
                      
                      <Space>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                        >
                          Save Configuration
                        </Button>
                        {tool.status === 'connected' && tool.enabled && (
                          <Button
                            icon={<SyncOutlined />}
                            onClick={() => handleSyncStart('jira')}
                            type="default"
                            style={{ 
                              backgroundColor: '#f6ffed', 
                              borderColor: '#b7eb8f',
                              color: '#52c41a'
                            }}
                          >
                            Sync Information
                          </Button>
                        )}
                      </Space>
                    </Form>
                  </div>
                ) : toolId === 'gitlab' ? (
                  <div>
                    {/* Connection Status Indicator */}
                    {tool.status === 'connected' && (
                      <Alert
                        message="GitLab Integration Active"
                        description="Your GitLab integration is properly configured and working."
                        type="success"
                        showIcon
                        style={{ marginBottom: '16px' }}
                      />
                    )}
                    {tool.status === 'error' && (
                      <Alert
                        message="Connection Error"
                        description="There was an issue with your GitLab configuration. Please check your credentials."
                        type="error"
                        showIcon
                        style={{ marginBottom: '16px' }}
                      />
                    )}
                    
                    <Form form={gitlabForm} layout="vertical">
                      <Form.Item 
                        label="API Token" 
                        name="apiKey"
                        rules={[{ required: !hasExistingGitLabToken, message: 'Please enter your GitLab API token' }]}
                        help={hasExistingGitLabToken ? "Leave unchanged to use existing token, or enter new token to update" : "Enter your GitLab API token"}
                      >
                        <Input.Password
                          placeholder={hasExistingGitLabToken ? "Enter new token to update existing" : "Enter GitLab API token"}
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label="Base URL" 
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter your GitLab base URL' }]}
                      >
                        <Input
                          placeholder="https://gitlab.com"
                        />
                      </Form.Item>
                      
                      <Space>
                        <Button 
                          type="primary" 
                          loading={loading[toolId]}
                          onClick={() => testConnection(toolId)}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[toolId]}
                          onClick={() => saveConfiguration(toolId)}
                          disabled={tool.status !== 'connected'}
                        >
                          Save Configuration
                        </Button>
                        {tool.status === 'connected' && tool.enabled && (
                          <Button
                            icon={<SyncOutlined />}
                            onClick={() => handleSyncStart('gitlab')}
                            type="default"
                            style={{ 
                              backgroundColor: '#f6ffed', 
                              borderColor: '#b7eb8f',
                              color: '#52c41a'
                            }}
                          >
                            Sync Information
                          </Button>
                        )}
                      </Space>
                    </Form>
                  </div>
                ) : (
                  <Form layout="vertical">
                    <Form.Item label="API Token" required>
                      <Input.Password
                        placeholder="Enter API token"
                        value={tool.apiKey}
                        onChange={(e) => handleToolUpdate(toolId, { apiKey: e.target.value })}
                      />
                    </Form.Item>
                    
                    {tool.baseUrl !== undefined && (
                      <Form.Item label="Base URL">
                        <Input
                          placeholder="Enter base URL"
                          value={tool.baseUrl}
                          onChange={(e) => handleToolUpdate(toolId, { baseUrl: e.target.value })}
                        />
                      </Form.Item>
                    )}
                    
                    {tool.organization !== undefined && (
                      <Form.Item label="Organization/Workspace">
                        <Input
                          placeholder="Enter organization name"
                          value={tool.organization}
                          onChange={(e) => handleToolUpdate(toolId, { organization: e.target.value })}
                        />
                      </Form.Item>
                    )}
                    
                    <Space>
                      <Button 
                        type="primary" 
                        loading={loading[toolId]}
                        onClick={() => testConnection(toolId)}
                      >
                        Test Connection
                      </Button>
                      <Button>
                        Save Configuration
                      </Button>
                    </Space>
                  </Form>
                )}
              </>
            )}
          </Card>
        ))}
      </div>

      {/* Sync Progress Modal */}
      <Modal
        title={`${activeSyncTool === 'gitlab' ? 'GitLab' : 'JIRA'} Information Sync`}
        visible={syncModalVisible}
        onCancel={closeSyncModal}
        footer={[
          <Button key="close" onClick={closeSyncModal} disabled={syncProgress.isRunning}>
            {syncProgress.isRunning ? 'Syncing...' : 'Close'}
          </Button>
        ]}
        width={600}
        closable={!syncProgress.isRunning}
        maskClosable={false}
      >
        <div style={{ marginBottom: '20px' }}>
          <Typography.Title level={4} style={{ marginBottom: '8px' }}>
            {syncProgress.currentPhase}
          </Typography.Title>
          
          <Progress 
            percent={syncProgress.progress} 
            status={syncProgress.isRunning ? 'active' : syncProgress.errors.length > 0 ? 'exception' : 'success'}
            strokeColor={syncProgress.errors.length > 0 ? '#ff4d4f' : '#52c41a'}
          />
          
          <div style={{ marginTop: '12px' }}>
            <Text type="secondary">
              {syncProgress.completedPhases.length} of {syncProgress.totalPhases} phases completed
            </Text>
          </div>
        </div>

        {/* Phase Progress */}
        <div style={{ marginBottom: '20px' }}>
          <Typography.Title level={5}>Sync Phases:</Typography.Title>
          <List
            size="small"
            dataSource={
              activeSyncTool === 'gitlab' 
                ? [
                    { key: 'projects', label: 'Projects' },
                    { key: 'issues', label: 'Issues' },
                    { key: 'merge_requests', label: 'Merge Requests' }
                  ]
                : [
                    { key: 'projects', label: 'Projects' },
                    { key: 'boards', label: 'Boards' },
                    { key: 'sprints', label: 'Sprints' },
                    { key: 'versions', label: 'Versions' },
                    { key: 'issues', label: 'Issues/Stories' }
                  ]
            }
            renderItem={(phase) => {
              const isCompleted = syncProgress.completedPhases.includes(phase.key);
              const isFailed = syncProgress.errors.includes(phase.key);
              const isCurrent = syncProgress.currentPhase.toLowerCase().includes(phase.key);
              
              return (
                <List.Item style={{ padding: '4px 0' }}>
                  <Space>
                    {isCompleted ? (
                      <CheckCircleOutlined style={{ color: '#52c41a' }} />
                    ) : isFailed ? (
                      <ExclamationCircleOutlined style={{ color: '#ff4d4f' }} />
                    ) : isCurrent ? (
                      <SyncOutlined spin style={{ color: '#1890ff' }} />
                    ) : (
                      <div style={{ width: '14px', height: '14px', border: '2px solid #d9d9d9', borderRadius: '50%' }} />
                    )}
                    <span style={{ 
                      color: isCompleted ? '#52c41a' : isFailed ? '#ff4d4f' : isCurrent ? '#1890ff' : '#666',
                      fontWeight: isCurrent ? 'bold' : 'normal'
                    }}>
                      {phase.label}
                    </span>
                  </Space>
                </List.Item>
              );
            }}
          />
        </div>

        {/* Results Summary */}
        {syncProgress.results?.results && (
          <div style={{ marginBottom: '20px' }}>
            <Typography.Title level={5}>Sync Results:</Typography.Title>
            <div style={{ backgroundColor: '#f6ffed', padding: '12px', borderRadius: '6px', fontSize: '12px' }}>
              {Object.entries(syncProgress.results.results).map(([phase, result]: [string, any]) => (
                <div key={phase} style={{ marginBottom: '4px' }}>
                  <strong style={{ textTransform: 'capitalize' }}>{phase}:</strong> 
                  {result.new_projects && ` New: ${result.new_projects}, Updated: ${result.updated_projects}`}
                  {result.new_boards && ` New: ${result.new_boards}, Updated: ${result.updated_boards}`}
                  {result.new_sprints && ` New: ${result.new_sprints}, Updated: ${result.updated_sprints}`}
                  {result.new_versions && ` New: ${result.new_versions}, Updated: ${result.updated_versions}`}
                  {result.new_issues && ` New: ${result.new_issues}, Updated: ${result.updated_issues}`}
                  {result.errors && result.errors.length > 0 && (
                    <span style={{ color: '#ff4d4f' }}> (Errors: {result.errors.length})</span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Errors */}
        {syncProgress.errors.length > 0 && (
          <Alert
            message="Some phases encountered issues"
            description={`Failed phases: ${syncProgress.errors.join(', ')}`}
            type="warning"
            showIcon
          />
        )}
      </Modal>
    </div>
  );
};

export default DevToolsPage;
