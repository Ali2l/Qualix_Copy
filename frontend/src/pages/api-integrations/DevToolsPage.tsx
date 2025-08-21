import React, { useState } from 'react';
import { Card, Form, Input, Button, Switch, Alert, Space, Typography, Tag } from 'antd';
import { GithubOutlined, BugOutlined, BranchesOutlined, CalendarOutlined, BookOutlined, SettingOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;

interface DevTool {
  name: string;
  enabled: boolean;
  apiKey?: string;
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
      baseUrl: '',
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

  const handleToolUpdate = async (toolId: string, values: Partial<DevTool>) => {
    setLoading({ ...loading, [toolId]: true });
    
    // Mock API call
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    setTools({
      ...tools,
      [toolId]: { ...tools[toolId], ...values }
    });
    
    setLoading({ ...loading, [toolId]: false });
  };

  const testConnection = async (toolId: string) => {
    setLoading({ ...loading, [toolId]: true });
    
    // Mock connection test
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    const success = Math.random() > 0.3; // 70% success rate for demo
    const status = success ? 'connected' : 'error';
    
    setTools({
      ...tools,
      [toolId]: { ...tools[toolId], status }
    });
    
    setLoading({ ...loading, [toolId]: false });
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
          </Card>
        ))}
      </div>
    </div>
  );
};

export default DevToolsPage;
