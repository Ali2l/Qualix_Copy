import React, { useState, useEffect } from 'react';
import { Card, Form, Input, Button, Switch, Alert, Space, Typography, Tag, message } from 'antd';
import { GithubOutlined, BugOutlined, BranchesOutlined, CalendarOutlined, BookOutlined, SettingOutlined } from '@ant-design/icons';
import { jiraService, JIRAConfigRequest } from '../../services/jiraService';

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
  const [hasExistingJiraToken, setHasExistingJiraToken] = useState(false);
  const [currentJiraToken, setCurrentJiraToken] = useState<string>('');

  // Load existing JIRA configuration on component mount
  useEffect(() => {
    const loadJiraConfig = async () => {
      try {
        const result = await jiraService.getConfig();
        if (result.success && result.config) {
          const isEnabled = result.config?.enabled || false;
          const hasToken = result.config?.has_token || false;
          
          setHasExistingJiraToken(hasToken);
          
          setTools(prev => ({
            ...prev,
            jira: {
              ...prev.jira,
              enabled: isEnabled,
              baseUrl: result.config?.base_url || prev.jira.baseUrl,
              email: result.config?.email || prev.jira.email,
              apiKey: hasToken ? '••••••••••••••••' : '',
              status: isEnabled ? 'connected' : 'disconnected'
            }
          }));
          
          // Update form values
          jiraForm.setFieldsValue({
            baseUrl: result.config?.base_url,
            email: result.config?.email,
            apiKey: hasToken ? '••••••••••••••••' : ''
          });
        }
      } catch (error) {
        console.error('Error loading JIRA config:', error);
      }
    };
    
    loadJiraConfig();
  }, [jiraForm, setHasExistingJiraToken]);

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
    
    message.info('Configuration saved for ' + tools[toolId].name);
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
    </div>
  );
};

export default DevToolsPage;
