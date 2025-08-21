import React, { useState, useEffect, useCallback } from 'react';
import { 
  Card, 
  Button, 
  Badge, 
  Modal, 
  Input, 
  Spin,
  message,
  Typography
} from 'antd';
import {
  LoadingOutlined,
  SettingOutlined,
  ExperimentOutlined,
  DeleteOutlined,
  LinkOutlined
} from '@ant-design/icons';

const { TextArea } = Input;
const { Text, Title } = Typography;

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

const AIProvidersPage: React.FC = () => {
  const [integrations, setIntegrations] = useState<Integration[]>([]);
  const [metadata, setMetadata] = useState<Record<string, IntegrationMetadata>>({});
  const [loading, setLoading] = useState(true);
  const [configDialogOpen, setConfigDialogOpen] = useState(false);
  const [selectedProvider, setSelectedProvider] = useState<string | null>(null);
  const [configForm, setConfigForm] = useState<Record<string, string>>({});
  const [testingProvider, setTestingProvider] = useState<string | null>(null);
  const [savingConfig, setSavingConfig] = useState(false);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      
      // Load metadata and integrations in parallel
      const [metadataRes, integrationsRes] = await Promise.all([
        fetch('/api/integrations/metadata'),
        fetch('/api/integrations?integration_type=ai_provider')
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
      connected: { label: 'Connected', variant: 'default' as const, className: 'bg-green-100 text-green-800' },
      token_expired: { label: 'Token Expired', variant: 'destructive' as const, className: 'bg-yellow-100 text-yellow-800' },
      not_configured: { label: 'Not Configured', variant: 'secondary' as const, className: 'bg-gray-100 text-gray-800' },
      error: { label: 'Error', variant: 'destructive' as const, className: 'bg-red-100 text-red-800' },
      testing: { label: 'Testing...', variant: 'outline' as const, className: 'bg-blue-100 text-blue-800' },
    };
    
    const config = statusConfig[status as keyof typeof statusConfig] || statusConfig.not_configured;
    
    return (
      <Badge 
        color={status === 'connected' ? 'green' : status === 'error' ? 'red' : status === 'token_expired' ? 'orange' : 'default'}
        style={{ backgroundColor: config.className.includes('bg-') ? undefined : config.className }}
      >
        {config.label}
      </Badge>
    );
  };

  const openConfigDialog = (providerName: string) => {
    setSelectedProvider(providerName);
    
    // Check if integration already exists
    const existingIntegration = integrations.find(i => i.service_name === providerName);
    if (existingIntegration) {
      // Pre-fill form with existing config (masked values will show as placeholders)
      const form: Record<string, string> = {};
      const providerMetadata = metadata[providerName];
      
      if (providerMetadata?.config_fields) {
        providerMetadata.config_fields.forEach(field => {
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
      const providerMetadata = metadata[providerName];
      
      if (providerMetadata?.config_fields) {
        providerMetadata.config_fields.forEach(field => {
          form[field.name] = '';
        });
      }
      
      setConfigForm(form);
    }
    
    setConfigDialogOpen(true);
  };

  const saveConfiguration = async () => {
    if (!selectedProvider) return;
    
    try {
      setSavingConfig(true);
      
      const providerMetadata = metadata[selectedProvider];
      const existingIntegration = integrations.find(i => i.service_name === selectedProvider);
      
      const requestData = {
        service_name: selectedProvider,
        integration_type: 'ai_provider',
        display_name: providerMetadata.display_name,
        description: providerMetadata.description,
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
      
      message.success(`${providerMetadata.display_name} configuration saved successfully.`);
      
      setConfigDialogOpen(false);
      setSelectedProvider(null);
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

  const testConnection = async (integrationId: string, providerName: string) => {
    try {
      setTestingProvider(providerName);
      
      const response = await fetch(`/api/integrations/${integrationId}/test`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      
      if (!response.ok) {
        throw new Error('Failed to test connection');
      }
      
      const result: TestResult = await response.json();
      
      if (result.success) {
        message.success(`Connection Successful: ${result.message}`);
      } else {
        message.error(`Connection Failed: ${result.message}`);
      }
      
      // Reload integrations to update status
      await loadData();
      
    } catch (error) {
      console.error('Failed to test connection:', error);
      message.error('Failed to test connection. Please try again.');
    } finally {
      setTestingProvider(null);
    }
  };

  const disconnectIntegration = async (integrationId: string, providerName: string) => {
    try {
      const response = await fetch(`/api/integrations/${integrationId}`, {
        method: 'DELETE'
      });
      
      if (!response.ok) {
        throw new Error('Failed to disconnect integration');
      }
      
      message.success(`${providerName} disconnected successfully.`);
      
      // Reload integrations
      await loadData();
      
    } catch (error) {
      console.error('Failed to disconnect integration:', error);
      message.error('Failed to disconnect integration. Please try again.');
    }
  };

  const getAIProviders = () => {
    return Object.entries(metadata).filter(([_, meta]) => meta.type === 'ai_provider');
  };

  const renderConfigField = (field: { name: string; required: boolean; sensitive: boolean }) => {
    const value = configForm[field.name] || '';
    const isPassword = field.sensitive || field.name.toLowerCase().includes('key') || field.name.toLowerCase().includes('token');
    
    return (
      <div key={field.name} style={{ marginBottom: 16 }}>
        <Text strong>
          {field.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
          {field.required && <span style={{ color: 'red', marginLeft: 4 }}>*</span>}
        </Text>
        {field.name === 'description' ? (
          <TextArea
            id={field.name}
            value={value}
            onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setConfigForm(prev => ({ ...prev, [field.name]: e.target.value }))}
            placeholder={`Enter ${field.name.replace(/_/g, ' ')}`}
            rows={3}
            style={{ marginTop: 4 }}
          />
        ) : (
          <Input
            id={field.name}
            type={isPassword ? 'password' : 'text'}
            value={value}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setConfigForm(prev => ({ ...prev, [field.name]: e.target.value }))}
            placeholder={field.sensitive ? '••••••••' : `Enter ${field.name.replace(/_/g, ' ')}`}
            required={field.required}
            style={{ marginTop: 4 }}
          />
        )}
      </div>
    );
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '16rem' }}>
        <Spin indicator={<LoadingOutlined style={{ fontSize: 32 }} spin />} />
      </div>
    );
  }

  return (
    <div style={{ padding: 24 }}>
      <div style={{ marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0, color: '#1f2937' }}>AI Providers</Title>
        <Text type="secondary" style={{ display: 'block', marginTop: 4 }}>
          Configure and manage AI service integrations for your applications.
        </Text>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 24 }}>
        {getAIProviders().map(([providerName, providerMetadata]) => {
          const integration = integrations.find(i => i.service_name === providerName);
          const isTesting = testingProvider === providerName;

          return (
            <Card key={providerName}>
              <div style={{ padding: 16, borderBottom: '1px solid #f0f0f0' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                    <span style={{ fontSize: 24 }}>{providerMetadata.icon}</span>
                    <div>
                      <Title level={4} style={{ margin: 0, fontSize: 18 }}>{providerMetadata.display_name}</Title>
                      <Text type="secondary" style={{ fontSize: 14 }}>
                        {providerMetadata.description}
                      </Text>
                    </div>
                  </div>
                  {integration && getStatusBadge(integration.status)}
                </div>
              </div>
              
              <div style={{ padding: 16 }}>
                {integration?.last_error && (
                  <div style={{ 
                    fontSize: 14, 
                    color: '#dc2626', 
                    backgroundColor: '#fef2f2', 
                    padding: 8, 
                    borderRadius: 4,
                    marginBottom: 16
                  }}>
                    {integration.last_error}
                  </div>
                )}
                
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <Button
                      type={integration ? "default" : "primary"}
                      size="small"
                      icon={<SettingOutlined />}
                      onClick={() => openConfigDialog(providerName)}
                    >
                      {integration ? 'Configure' : 'Connect'}
                    </Button>
                    
                    {integration && (
                      <Button
                        size="small"
                        icon={isTesting ? <LoadingOutlined spin /> : <ExperimentOutlined />}
                        onClick={() => testConnection(integration.id, providerName)}
                        disabled={isTesting}
                      >
                        Test
                      </Button>
                    )}
                  </div>
                  
                  <div style={{ display: 'flex', gap: 4 }}>
                    <Button
                      type="text"
                      size="small"
                      icon={<LinkOutlined />}
                      href={providerMetadata.documentation_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    />
                    
                    {integration && (
                      <Button
                        type="text"
                        size="small"
                        icon={<DeleteOutlined />}
                        danger
                        onClick={() => disconnectIntegration(integration.id, providerMetadata.display_name)}
                      />
                    )}
                  </div>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Configuration Modal */}
      <Modal
        title={`Configure ${selectedProvider && metadata[selectedProvider]?.display_name}`}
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
        <Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
          Enter your API credentials and configuration settings.
        </Text>
        
        <div>
          {selectedProvider && metadata[selectedProvider]?.config_fields.map(renderConfigField)}
        </div>
      </Modal>
    </div>
  );
};

export default AIProvidersPage;
