import React, { useState, useEffect, useCallback } from 'react';
import {
  Card,
  Button,
  Badge,
  Modal,
  Input,
  Form,
  Space,
  Spin,
  message,
  Typography,
  Tooltip
} from 'antd';
import {
  SettingOutlined,
  ExperimentOutlined,
  DeleteOutlined,
  ExportOutlined,
  LoadingOutlined
} from '@ant-design/icons';

const { TextArea } = Input;
const { Title, Text } = Typography;

interface Integration {
  id: string;
  service_name: string;
  integration_type: string;
  display_name: string;
  description?: string;
  config: Record<string, any>;
  status: 'connected' | 'token_expired' | 'not_configured' | 'error' | 'testing';
  last_checked_at?: string;
  last_error?: string;
  enabled: boolean;
  created_at?: string;
  updated_at?: string;
}

interface IntegrationMetadata {
  display_name: string;
  description: string;
  type: string;
  icon: string;
  documentation_url: string;
  config_fields: Array<{
    name: string;
    required: boolean;
    sensitive: boolean;
  }>;
}

interface TestResult {
  success: boolean;
  status: string;
  message: string;
  details?: Record<string, any>;
  tested_at: string;
}

const DevToolsPage: React.FC = () => {
  const [integrations, setIntegrations] = useState<Integration[]>([]);
  const [metadata, setMetadata] = useState<Record<string, IntegrationMetadata>>({});
  const [loading, setLoading] = useState(true);
  const [configDialogOpen, setConfigDialogOpen] = useState(false);
  const [selectedTool, setSelectedTool] = useState<string | null>(null);
  const [configForm, setConfigForm] = useState<Record<string, string>>({});
  const [testingTool, setTestingTool] = useState<string | null>(null);
  const [savingConfig, setSavingConfig] = useState(false);
  const [form] = Form.useForm();

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      
      // Load metadata and integrations in parallel
      const [metadataRes, integrationsRes] = await Promise.all([
        fetch('/api/integrations/metadata'),
        fetch('/api/integrations?integration_type=dev_tool')
      ]);
      
      if (!metadataRes.ok || !integrationsRes.ok) {
        throw new Error('Failed to load data');
      }
      
      const metadataData = await metadataRes.json();
      const integrationsData = await integrationsRes.json();
      
      setMetadata(metadataData.metadata || {});
      setIntegrations(integrationsData || []);
      
    } catch (error) {
      console.error('Failed to load integrations:', error);
      message.error('Failed to load integrations. Please try again.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);


  const getStatusBadge = (status: string) => {
    const statusConfig = {
      connected: { label: 'Connected', color: 'green' },
      token_expired: { label: 'Token Expired', color: 'orange' },
      not_configured: { label: 'Not Configured', color: 'default' },
      error: { label: 'Error', color: 'red' },
      testing: { label: 'Testing...', color: 'blue' },
    };
    
    const config = statusConfig[status as keyof typeof statusConfig] || statusConfig.not_configured;
    
    return (
      <Badge color={config.color}>
        {config.label}
      </Badge>
    );
  };

  const openConfigDialog = (toolName: string) => {
    setSelectedTool(toolName);
    
    // Check if integration already exists
    const existingIntegration = integrations.find(i => i.service_name === toolName);
    if (existingIntegration) {
      // Pre-fill form with existing config (masked values will show as placeholders)
      const form: Record<string, string> = {};
      const toolMetadata = metadata[toolName];
      
      if (toolMetadata?.config_fields) {
        toolMetadata.config_fields.forEach(field => {
          const existingValue = existingIntegration.config[field.name];
          if (existingValue && !field.sensitive) {
            form[field.name] = existingValue;
          } else {
            form[field.name] = '';
          }
        });
      }
      
      setConfigForm(form);
    } else {
      // Initialize empty form
      const form: Record<string, string> = {};
      const toolMetadata = metadata[toolName];
      
      if (toolMetadata?.config_fields) {
        toolMetadata.config_fields.forEach(field => {
          form[field.name] = '';
        });
      }
      
      setConfigForm(form);
    }
    
    setConfigDialogOpen(true);
  };

  const saveConfiguration = async () => {
    if (!selectedTool) return;
    
    try {
      setSavingConfig(true);
      
      const toolMetadata = metadata[selectedTool];
      const existingIntegration = integrations.find(i => i.service_name === selectedTool);
      
      const requestData = {
        service_name: selectedTool,
        integration_type: 'dev_tool',
        display_name: toolMetadata.display_name,
        description: toolMetadata.description,
        config: configForm,
        enabled: true
      };
      
      let response;
      if (existingIntegration) {
        // Update existing integration
        response = await fetch(`/api/integrations/${existingIntegration.id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            config: configForm,
            enabled: true
          })
        });
      } else {
        // Create new integration
        response = await fetch('/api/integrations', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(requestData)
        });
      }
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to save configuration');
      }
      
      message.success(`${toolMetadata.display_name} configuration saved successfully.`);
      
      setConfigDialogOpen(false);
      setSelectedTool(null);
      setConfigForm({});
      
      // Reload integrations
      await loadData();
      
    } catch (error) {
      console.error('Failed to save configuration:', error);
      message.error(error instanceof Error ? error.message : 'Failed to save configuration');
    } finally {
      setSavingConfig(false);
    }
  };

  const testConnection = async (integrationId: string, toolName: string) => {
    try {
      setTestingTool(toolName);
      
      const response = await fetch(`/api/integrations/${integrationId}/test`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      
      if (!response.ok) {
        throw new Error('Failed to test connection');
      }
      
      const result: TestResult = await response.json();
      
      if (result.success) {
        message.success(result.message);
      } else {
        message.error(result.message);
      }
      
      // Reload integrations to update status
      await loadData();
      
    } catch (error) {
      console.error('Failed to test connection:', error);
      message.error('Failed to test connection. Please try again.');
    } finally {
      setTestingTool(null);
    }
  };

  const disconnectIntegration = async (integrationId: string, toolName: string) => {
    try {
      const response = await fetch(`/api/integrations/${integrationId}`, {
        method: 'DELETE'
      });
      
      if (!response.ok) {
        throw new Error('Failed to disconnect integration');
      }
      
      message.success(`${toolName} disconnected successfully.`);
      
      // Reload integrations
      await loadData();
      
    } catch (error) {
      console.error('Failed to disconnect integration:', error);
      message.error('Failed to disconnect integration. Please try again.');
    }
  };

  const getDevTools = () => {
    return Object.entries(metadata).filter(([_, meta]) => meta.type === 'dev_tool');
  };

  const renderConfigField = (field: { name: string; required: boolean; sensitive: boolean }) => {
    const value = configForm[field.name] || '';
    const isPassword = field.sensitive || field.name.toLowerCase().includes('key') || field.name.toLowerCase().includes('token');
    const label = field.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    
    return (
      <Form.Item
        key={field.name}
        label={
          <span>
            {label}
            {field.required && <span style={{ color: 'red', marginLeft: 4 }}>*</span>}
          </span>
        }
        name={field.name}
        rules={[{ required: field.required, message: `Please enter ${label.toLowerCase()}` }]}
      >
        {field.name === 'description' ? (
          <TextArea
            value={value}
            onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => 
              setConfigForm(prev => ({ ...prev, [field.name]: e.target.value }))
            }
            placeholder={`Enter ${field.name.replace(/_/g, ' ')}`}
            rows={3}
          />
        ) : (
          <Input
            type={isPassword ? 'password' : 'text'}
            value={value}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => 
              setConfigForm(prev => ({ ...prev, [field.name]: e.target.value }))
            }
            placeholder={field.sensitive ? '••••••••' : `Enter ${field.name.replace(/_/g, ' ')}`}
          />
        )}
      </Form.Item>
    );
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '200px' }}>
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px' }}>
        <Title level={2}>Development Tools</Title>
        <Text type="secondary">
          Connect your development tools to streamline workflows and automate processes.
        </Text>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))', gap: '24px' }}>
        {getDevTools().map(([toolName, toolMetadata]) => {
          const integration = integrations.find(i => i.service_name === toolName);
          const isTesting = testingTool === toolName;

          return (
            <Card key={toolName} style={{ position: 'relative' }}>
              <div style={{ padding: '16px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <span style={{ fontSize: '24px' }}>{toolMetadata.icon}</span>
                    <div>
                      <Title level={4} style={{ margin: 0 }}>{toolMetadata.display_name}</Title>
                      <Text type="secondary" style={{ fontSize: '12px' }}>
                        {toolMetadata.description}
                      </Text>
                    </div>
                  </div>
                  {integration && getStatusBadge(integration.status)}
                </div>
                
                {integration?.last_error && (
                  <div style={{ 
                    fontSize: '12px', 
                    color: '#ff4d4f', 
                    backgroundColor: '#fff2f0', 
                    padding: '8px', 
                    borderRadius: '6px',
                    marginBottom: '16px'
                  }}>
                    {integration.last_error}
                  </div>
                )}
                
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Space>
                    <Button
                      type={integration ? "default" : "primary"}
                      size="small"
                      icon={<SettingOutlined />}
                      onClick={() => openConfigDialog(toolName)}
                    >
                      {integration ? 'Configure' : 'Connect'}
                    </Button>
                    
                    {integration && (
                      <Button
                        size="small"
                        icon={isTesting ? <LoadingOutlined /> : <ExperimentOutlined />}
                        onClick={() => testConnection(integration.id, toolName)}
                        loading={isTesting}
                      >
                        Test
                      </Button>
                    )}
                  </Space>
                  
                  <Space>
                    <Tooltip title="Documentation">
                      <Button
                        type="text"
                        size="small"
                        icon={<ExportOutlined />}
                        href={toolMetadata.documentation_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      />
                    </Tooltip>
                    
                    {integration && (
                      <Tooltip title="Disconnect">
                        <Button
                          type="text"
                          size="small"
                          icon={<DeleteOutlined />}
                          onClick={() => disconnectIntegration(integration.id, toolMetadata.display_name)}
                          danger
                        />
                      </Tooltip>
                    )}
                  </Space>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Configuration Modal */}
      <Modal
        title={`Configure ${selectedTool && metadata[selectedTool]?.display_name}`}
        open={configDialogOpen}
        onCancel={() => setConfigDialogOpen(false)}
        footer={[
          <Button key="cancel" onClick={() => setConfigDialogOpen(false)}>
            Cancel
          </Button>,
          <Button
            key="save"
            type="primary"
            loading={savingConfig}
            onClick={saveConfiguration}
          >
            Save Configuration
          </Button>
        ]}
        width={500}
      >
        <div style={{ marginBottom: '16px' }}>
          <Text type="secondary">
            Enter your API credentials and configuration settings.
          </Text>
        </div>
        
        <Form form={form} layout="vertical">
          {selectedTool && metadata[selectedTool]?.config_fields.map(renderConfigField)}
        </Form>
      </Modal>
    </div>
  );
};

export default DevToolsPage;
