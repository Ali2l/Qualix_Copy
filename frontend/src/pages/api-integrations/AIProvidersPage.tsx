import React, { useState, useEffect, useMemo } from 'react';
import { Card, Form, Input, Button, Switch, message, Typography, Alert, Row, Col, Space, Tag, Modal, Select } from 'antd';
import { RobotOutlined, CloudOutlined, DesktopOutlined, PlusOutlined, DeleteOutlined } from '@ant-design/icons';
import { aiProvidersService } from '../../services/aiProvidersService';

const { Title, Text } = Typography;

interface AIProvider {
  name: string;
  enabled: boolean;
  apiKey: string;
  baseUrl?: string;
  model?: string;
  status: 'connected' | 'disconnected' | 'error';
  description?: string;
  icon?: React.ReactNode;
  color?: string;
  category: 'cloud' | 'local';
  availableModels?: string[];
  // Local LLM specific fields
  httpMethod?: string;
  requestBody?: string;
  curlCommand?: string;
  configType?: 'manual' | 'curl';
  isCustomLocal?: boolean; // To distinguish custom local LLMs from predefined ones
}

const AIProvidersPage: React.FC = () => {
  const [providers, setProviders] = useState<Record<string, AIProvider>>({
    openai: {
      name: 'OpenAI',
      enabled: false,
      apiKey: '',
      model: '',
      status: 'disconnected',
      description: 'GPT-4, GPT-3.5-turbo, and other advanced models',
      icon: '🤖',
      color: '#00a67e',
      category: 'cloud'
    },
    gemini: {
      name: 'Google Gemini',
      enabled: false,
      apiKey: '',
      model: '',
      status: 'disconnected',
      description: 'Gemini Pro and Ultra models',
      icon: '✨',
      color: '#4285f4',
      category: 'cloud'
    },
    deepseek: {
      name: 'DeepSeek',
      enabled: false,
      apiKey: '',
      model: '',
      status: 'disconnected',
      description: 'DeepSeek Coder and Chat models',
      icon: '🔍',
      color: '#6366f1',
      category: 'cloud'
    },
    cohere: {
      name: 'Cohere',
      enabled: false,
      apiKey: '',
      model: '',
      status: 'disconnected',
      description: 'Command and Embed models for text generation',
      icon: '🔗',
      color: '#ff6b35',
      category: 'cloud'
    }
  });

  const [loading, setLoading] = useState<Record<string, boolean>>({});
  
  // Custom Local LLMs state
  const [customLocalLLMs, setCustomLocalLLMs] = useState<Record<string, AIProvider>>({});
  const [showAddLocalModal, setShowAddLocalModal] = useState(false);
  const [addLocalForm] = Form.useForm();
  const [customLLMForms, setCustomLLMForms] = useState<Record<string, any>>({});

  // Initialize forms for each provider
  const [openaiForm] = Form.useForm();
  const [geminiForm] = Form.useForm();
  const [deepseekForm] = Form.useForm();
  const [cohereForm] = Form.useForm();

  const forms: Record<string, any> = useMemo(() => ({
    openai: openaiForm,
    gemini: geminiForm,
    deepseek: deepseekForm,
    cohere: cohereForm,
    ...customLLMForms
  }), [openaiForm, geminiForm, deepseekForm, cohereForm, customLLMForms]);

  // Load existing configurations on component mount
  useEffect(() => {
    const loadConfigurations = async () => {
      try {
        const result = await aiProvidersService.getAllConfigs();
        if (result.success && result.providers) {
          setProviders(prevProviders => {
            const updatedProviders = { ...prevProviders };
            
            result.providers!.forEach((config: any) => {
              const providerId = config.provider_id;
              if (updatedProviders[providerId]) {
                // If there's a saved configuration, enable the provider and show as connected
                updatedProviders[providerId] = {
                  ...updatedProviders[providerId],
                  enabled: true, // Always enable if there's a saved config
                  apiKey: config.api_key ? '••••••••••••••••' : '',
                  baseUrl: config.base_url || updatedProviders[providerId].baseUrl,
                  status: 'connected', // Show as connected if config exists
                  availableModels: config.models || []
                };
              }
            });

            return updatedProviders;
          });


          // Update form fields after state is set
          setTimeout(() => {
            result.providers!.forEach((config: any) => {
              const providerId = config.provider_id;
              const form = forms[providerId];
              if (form) {
                form.setFieldsValue({
                  apiKey: config.api_key ? '••••••••••••••••' : '',
                  baseUrl: config.base_url || ''
                });
              }
            });
          }, 0);
        }
      } catch (error) {
        console.error('Error loading AI provider configurations:', error);
      }
    };
    
    loadConfigurations();
  }, [forms]);

  // Test AI provider connection using service
  const testConnection = async (providerId: string) => {
    const provider = providers[providerId] || customLocalLLMs[providerId];
    if (!provider) {
      message.error('Provider not found');
      return;
    }

    // For local LLMs, validate required fields based on config type
    if (provider.category === 'local' && provider.isCustomLocal) {
      if (provider.configType === 'curl' && !provider.curlCommand) {
        message.error('Please enter cURL command first');
        return;
      }
      if (provider.configType === 'manual' && (!provider.baseUrl || !provider.httpMethod)) {
        message.error('Please enter base URL and HTTP method first');
        return;
      }
    } else if (!provider.apiKey && provider.category === 'cloud') {
      message.error('Please enter API key first');
      return;
    }

    setLoading(prev => ({ ...prev, [providerId]: true }));
    message.loading(`Testing ${provider.name} connection...`, 2);
    
    try {
      const result = await aiProvidersService.testConnection(
        providerId,
        provider.apiKey,
        provider.baseUrl,
        provider.httpMethod,
        provider.requestBody,
        provider.curlCommand,
        provider.configType
      );
      
      if (result.success) {
        // Store models in provider state
        const updatedProvider = { 
          ...provider, 
          status: 'connected' as const,
          availableModels: result.models || []
        };
        
        // Update the appropriate state based on provider type
        if (provider.isCustomLocal) {
          setCustomLocalLLMs(prev => ({
            ...prev,
            [providerId]: updatedProvider
          }));
        } else {
          setProviders(prev => ({
            ...prev,
            [providerId]: updatedProvider
          }));
        }
        
        message.destroy();
        message.success(`${provider.name} connected successfully. Found ${result.modelsCount || 0} models.`);
      } else {
        const errorProvider = { ...provider, status: 'error' as const };
        
        if (provider.isCustomLocal) {
          setCustomLocalLLMs(prev => ({
            ...prev,
            [providerId]: errorProvider
          }));
        } else {
          setProviders(prev => ({
            ...prev,
            [providerId]: errorProvider
          }));
        }
        message.destroy();
        message.error(result.message);
      }
    } catch (error) {
      const errorProvider = { ...provider, status: 'error' as const };
      
      if (provider.isCustomLocal) {
        setCustomLocalLLMs(prev => ({
          ...prev,
          [providerId]: errorProvider
        }));
      } else {
        setProviders(prev => ({
          ...prev,
          [providerId]: errorProvider
        }));
      }
      message.destroy();
      message.error(`Failed to connect to ${provider.name}: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(prev => ({ ...prev, [providerId]: false }));
    }
  };

  const handleProviderToggle = (providerId: string, enabled: boolean) => {
    const provider = providers[providerId] || customLocalLLMs[providerId];
    
    if (!provider) {
      message.error('Provider not found');
      return;
    }
    
    // Update immediately for both enabling and disabling
    handleProviderUpdate(providerId, 'enabled', enabled);
  };

  const handleProviderUpdate = async (providerId: string, field: string, value: any) => {
    const provider = providers[providerId] || customLocalLLMs[providerId];
    const isCustomLocal = provider?.isCustomLocal;
    
    // Handle toggle off (disconnect) - update UI immediately then cleanup backend
    if (field === 'enabled' && value === false) {
      // Update UI immediately for better UX
      if (isCustomLocal) {
        setCustomLocalLLMs(prev => ({
          ...prev,
          [providerId]: { 
            ...prev[providerId], 
            enabled: false,
            status: 'disconnected',
            availableModels: []
          }
        }));
      } else {
        setProviders(prev => ({
          ...prev,
          [providerId]: { 
            ...prev[providerId], 
            enabled: false,
            apiKey: '',
            status: 'disconnected',
            availableModels: []
          }
        }));
      }
      
      // Clear the form
      const form = forms[providerId];
      if (form) {
        form.resetFields();
      }
      
      // Show immediate success message
      message.success(`${provider.name} disabled successfully`);
      
      // Cleanup backend in the background
      try {
        setLoading(prev => ({ ...prev, [providerId]: true }));
        const result = await aiProvidersService.deleteConfig(providerId);
        if (!result.success) {
          console.error('Failed to delete provider config from backend:', result.message);
          // Don't show error to user since UI already updated successfully
        }
      } catch (error) {
        console.error('Error deleting provider config:', error);
        // Don't show error to user since UI already updated successfully
      } finally {
        setLoading(prev => ({ ...prev, [providerId]: false }));
      }
      
      return;
    }
    
    // Handle other field updates including toggle on (enable)
    if (isCustomLocal) {
      setCustomLocalLLMs(prev => ({
        ...prev,
        [providerId]: { ...prev[providerId], [field]: value }
      }));
    } else {
      setProviders(prev => ({
        ...prev,
        [providerId]: { ...prev[providerId], [field]: value }
      }));
    }
    
    // If enabling a provider, show a success message
    if (field === 'enabled' && value === true) {
      message.success(`${provider.name} enabled. You can now configure and test the connection.`);
    }
  };

  const saveConfiguration = async (providerId: string) => {
    const provider = providers[providerId] || customLocalLLMs[providerId];
    if (!provider || provider.status !== 'connected') {
      message.error('Please test connection first');
      return;
    }

    setLoading(prev => ({ ...prev, [providerId]: true }));
    message.loading(`Saving ${provider.name} configuration...`, 2);
    
    try {
      const result = await aiProvidersService.saveConfig({
        providerId,
        name: provider.name,
        apiKey: provider.apiKey,
        baseUrl: provider.baseUrl,
        enabled: provider.enabled,
        status: provider.status,
        availableModels: provider.availableModels || [],
        httpMethod: provider.httpMethod,
        requestBody: provider.requestBody,
        curlCommand: provider.curlCommand,
        configType: provider.configType
      });

      if (result.success) {
        message.destroy();
        message.success(result.message || `${provider.name} configuration saved successfully!`);
      } else {
        message.destroy();
        message.error(result.message || `Failed to save ${provider.name} configuration`);
      }
    } catch (error) {
      message.destroy();
      message.error(`Failed to save configuration: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(prev => ({ ...prev, [providerId]: false }));
    }
  };

  // Add custom local LLM function
  const addCustomLocalLLM = () => {
    const values = addLocalForm.getFieldsValue();
    const providerId = `custom-local-${Date.now()}`;
    
    const newProvider: AIProvider = {
      name: values.name,
      enabled: true,
      apiKey: values.apiKey || '',
      baseUrl: values.baseUrl || '',
      status: 'disconnected',
      category: 'local',
      isCustomLocal: true,
      configType: values.configType,
      httpMethod: values.httpMethod,
      requestBody: values.requestBody,
      curlCommand: values.curlCommand,
      icon: '🤖',
      color: '#059669',
      description: 'Custom Local LLM'
    };
    
    // Add to custom local LLMs state
    setCustomLocalLLMs(prev => ({
      ...prev,
      [providerId]: newProvider
    }));
    
    // Close modal and reset form
    setShowAddLocalModal(false);
    addLocalForm.resetFields();
    
    message.success('Custom Local LLM added successfully');
  };

  const removeCustomLocalLLM = (providerId: string) => {
    Modal.confirm({
      title: 'Remove Custom LLM',
      content: 'Are you sure you want to remove this custom local LLM?',
      okText: 'Yes, Remove',
      cancelText: 'Cancel',
      onOk: () => {
        setCustomLocalLLMs(prev => {
          const updated = { ...prev };
          delete updated[providerId];
          return updated;
        });
        
        setCustomLLMForms(prev => {
          const updated = { ...prev };
          delete updated[providerId];
          return updated;
        });
        
        message.success('Custom Local LLM removed successfully');
      }
    });
  };

  // Filter providers by category
  const cloudProviders = Object.entries(providers).filter(([_, provider]) => provider.category === 'cloud');
  const customLocalProviders = Object.entries(customLocalLLMs);

  return (
    <div style={{ padding: '24px', maxWidth: '1400px', margin: '0 auto' }}>
      <div style={{ marginBottom: '32px' }}>
        <Title level={2} style={{ margin: 0, marginBottom: '8px' }}>
          <RobotOutlined style={{ marginRight: '12px', color: '#1890ff' }} />
          AI Providers
        </Title>
        <Text type="secondary" style={{ fontSize: '16px', lineHeight: '1.5' }}>
          Configure AI providers for test case generation and other AI-powered features in Qualix
        </Text>
      </div>

      <Alert
        message="Security Notice"
        description="API keys are encrypted and stored securely. Never share your API keys with unauthorized users."
        type="info"
        showIcon
        style={{ marginBottom: '32px' }}
      />

      {/* Cloud Providers Section */}
      <div style={{ marginBottom: '40px' }}>
        <Title level={3} style={{ marginBottom: '24px', color: '#1890ff' }}>
          <CloudOutlined style={{ marginRight: '8px' }} />
          Cloud Providers
        </Title>
        
        <Row gutter={[24, 24]} justify="start">
          {cloudProviders.map(([providerId, provider]) => (
            <Col key={providerId} xs={24} sm={24} md={12} lg={12} xl={12}>
              <Card 
                style={{
                  height: '100%',
                  borderRadius: '8px',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
                  border: '1px solid #f0f0f0'
                }}
                size="small"
                title={
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '4px 0'
                  }}>
                    <Space size={8}>
                      <span style={{ fontSize: '16px', color: provider.color }}>{provider.icon}</span>
                      <span style={{ fontSize: '14px', fontWeight: '600' }}>{provider.name}</span>
                      <Tag 
                        color={provider.status === 'connected' ? 'success' : provider.status === 'error' ? 'error' : 'default'}
                        style={{ fontSize: '10px', padding: '0 6px' }}
                      >
                        {provider.status.toUpperCase()}
                      </Tag>
                    </Space>
                    <Switch
                      key={`switch-${providerId}-${provider.enabled}`}
                      size="small"
                      checked={provider.enabled}
                      onChange={(enabled) => handleProviderToggle(providerId, enabled)}
                      loading={loading[providerId]}
                    />
                  </div>
                }
                bodyStyle={{ padding: '16px', fontSize: '12px' }}
              >
                {provider.enabled && (
                  <>
                    {/* Status Indicator */}
                    {provider.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {provider.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form form={forms[providerId]} layout="vertical" style={{ flex: 1 }}>
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Key</span>}
                        name="apiKey"
                        rules={[{ required: true, message: 'Please enter your API key' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder="Enter API key"
                          value={provider.apiKey}
                          onChange={(e) => handleProviderUpdate(providerId, 'apiKey', e.target.value)}
                        />
                      </Form.Item>
                      
                      {/* Show available models after connection */}
                      {provider.status === 'connected' && provider.availableModels && provider.availableModels.length > 0 && (
                        <div style={{ 
                          padding: '8px 12px', 
                          backgroundColor: '#f6ffed', 
                          border: '1px solid #b7eb8f', 
                          borderRadius: '4px', 
                          marginBottom: '8px',
                          fontSize: '12px'
                        }}>
                          <Text strong style={{ color: '#52c41a', fontSize: '12px' }}>
                            Available Models ({provider.availableModels.length}):
                          </Text>
                          <div style={{ marginTop: '4px', maxHeight: '60px', overflowY: 'auto' }}>
                            {provider.availableModels.slice(0, 5).map(model => (
                              <div key={model} style={{ color: '#666', fontSize: '11px' }}>• {model}</div>
                            ))}
                            {provider.availableModels.length > 5 && (
                              <div style={{ color: '#666', fontSize: '11px' }}>... and {provider.availableModels.length - 5} more</div>
                            )}
                          </div>
                        </div>
                      )}
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[providerId]}
                          onClick={() => testConnection(providerId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[providerId]}
                          onClick={() => saveConfiguration(providerId)}
                          disabled={provider.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                    </div>
                  </>
                )}
              </Card>
            </Col>
          ))}
        </Row>
      </div>

      {/* Local Providers Section */}
      <div>
        <Title level={3} style={{ marginBottom: '24px', color: '#52c41a' }}>
          <DesktopOutlined style={{ marginRight: '8px' }} />
          Local & Self-Hosted
        </Title>
        
        <Row gutter={[24, 24]} justify="start">
          {/* Custom Local Providers */}
          {customLocalProviders.map(([providerId, provider]) => (
            <Col key={providerId} xs={24} sm={24} md={12} lg={12} xl={12}>
              <Card 
                style={{
                  height: '100%',
                  borderRadius: '8px',
                  boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
                  border: '1px solid #f0f0f0'
                }}
                size="small"
                title={
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '4px 0'
                  }}>
                    <Space size={8}>
                      <span style={{ fontSize: '16px', color: provider.color }}>{provider.icon}</span>
                      <span style={{ fontSize: '14px', fontWeight: '600' }}>{provider.name}</span>
                      <Tag 
                        color={provider.status === 'connected' ? 'success' : provider.status === 'error' ? 'error' : 'default'}
                        style={{ fontSize: '10px', padding: '0 6px' }}
                      >
                        {provider.status.toUpperCase()}
                      </Tag>
                    </Space>
                    <Space size={8}>
                      <Button 
                        type="text" 
                        danger 
                        size="small"
                        icon={<DeleteOutlined />}
                        onClick={() => removeCustomLocalLLM(providerId)}
                      />
                      <Switch
                        key={`switch-${providerId}-${provider.enabled}`}
                        size="small"
                        checked={provider.enabled}
                        onChange={(enabled) => handleProviderToggle(providerId, enabled)}
                        loading={loading[providerId]}
                      />
                    </Space>
                  </div>
                }
                bodyStyle={{ padding: '16px', fontSize: '12px' }}
              >
                {provider.enabled && (
                  <>
                    {/* Status Indicator */}
                    {provider.status === 'connected' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#f6ffed', 
                        border: '1px solid #b7eb8f', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#52c41a',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✓ Connected
                      </div>
                    )}
                    {provider.status === 'error' && (
                      <div style={{ 
                        padding: '4px 8px', 
                        backgroundColor: '#fff2f0', 
                        border: '1px solid #ffccc7', 
                        borderRadius: '4px', 
                        marginBottom: '8px',
                        fontSize: '12px',
                        color: '#ff4d4f',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}>
                        ✗ Error
                      </div>
                    )}
                    
                    <Form layout="vertical" style={{ flex: 1 }}>
                      {provider.configType === 'curl' ? (
                        <Form.Item 
                          label={<span style={{fontSize: '14px', fontWeight: '500'}}>cURL Command</span>}
                          style={{ marginBottom: '16px' }}
                        >
                          <Input.TextArea
                            placeholder="curl -X POST http://localhost:8080/v1/chat/completions..."
                            value={provider.curlCommand}
                            onChange={(e) => handleProviderUpdate(providerId, 'curlCommand', e.target.value)}
                            rows={3}
                          />
                        </Form.Item>
                      ) : (
                        <>
                          <Form.Item 
                            label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                            style={{ marginBottom: '16px' }}
                          >
                            <Input
                              placeholder="http://localhost:8080/v1/chat/completions"
                              value={provider.baseUrl}
                              onChange={(e) => handleProviderUpdate(providerId, 'baseUrl', e.target.value)}
                            />
                          </Form.Item>
                          
                          <Form.Item 
                            label={<span style={{fontSize: '14px', fontWeight: '500'}}>HTTP Method</span>}
                            style={{ marginBottom: '16px' }}
                          >
                            <Select
                              value={provider.httpMethod}
                              onChange={(value) => handleProviderUpdate(providerId, 'httpMethod', value)}
                              style={{ width: '100%' }}
                            >
                              <Select.Option value="POST">POST</Select.Option>
                              <Select.Option value="GET">GET</Select.Option>
                              <Select.Option value="PUT">PUT</Select.Option>
                            </Select>
                          </Form.Item>
                          
                          <Form.Item 
                            label={<span style={{fontSize: '14px', fontWeight: '500'}}>Request Body (JSON)</span>}
                            style={{ marginBottom: '16px' }}
                          >
                            <Input.TextArea
                              placeholder='{"model": "llama3", "messages": [{"role": "user", "content": "test"}]}'
                              value={provider.requestBody}
                              onChange={(e) => handleProviderUpdate(providerId, 'requestBody', e.target.value)}
                              rows={3}
                            />
                          </Form.Item>
                        </>
                      )}
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>API Key (Optional)</span>}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder="Enter API key if required"
                          value={provider.apiKey}
                          onChange={(e) => handleProviderUpdate(providerId, 'apiKey', e.target.value)}
                        />
                      </Form.Item>
                      
                      {/* Show available models after connection */}
                      {provider.status === 'connected' && provider.availableModels && provider.availableModels.length > 0 && (
                        <div style={{ 
                          padding: '8px 12px', 
                          backgroundColor: '#f6ffed', 
                          border: '1px solid #b7eb8f', 
                          borderRadius: '4px', 
                          marginBottom: '8px',
                          fontSize: '12px'
                        }}>
                          <Text strong style={{ color: '#52c41a', fontSize: '12px' }}>
                            Available Models ({provider.availableModels.length}):
                          </Text>
                          <div style={{ marginTop: '4px', maxHeight: '60px', overflowY: 'auto' }}>
                            {provider.availableModels.slice(0, 5).map(model => (
                              <div key={model} style={{ color: '#666', fontSize: '11px' }}>• {model}</div>
                            ))}
                            {provider.availableModels.length > 5 && (
                              <div style={{ color: '#666', fontSize: '11px' }}>... and {provider.availableModels.length - 5} more</div>
                            )}
                          </div>
                        </div>
                      )}
                    </Form>
                      
                    <div style={{ 
                      marginTop: 'auto', 
                      paddingTop: '16px',
                      borderTop: '1px solid #f0f0f0',
                      display: 'flex', 
                      flexDirection: 'column', 
                      gap: '10px'
                    }}>
                      <div style={{ display: 'flex', gap: '10px' }}>
                        <Button 
                          type="primary" 
                          loading={loading[providerId]}
                          onClick={() => testConnection(providerId)}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Test Connection
                        </Button>
                        <Button
                          loading={loading[providerId]}
                          onClick={() => saveConfiguration(providerId)}
                          disabled={provider.status !== 'connected'}
                          style={{ flex: 1, fontSize: '13px' }}
                        >
                          Save Config
                        </Button>
                      </div>
                    </div>
                  </>
                )}
              </Card>
            </Col>
          ))}
          
          {/* Add Local LLM Card */}
          <Col xs={24} sm={24} md={12} lg={12} xl={12}>
            <Card
              style={{
                height: '100%',
                borderRadius: '8px',
                boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
                border: '2px dashed #d9d9d9',
                cursor: 'pointer'
              }}
              size="small"
              bodyStyle={{ 
                padding: '40px 16px', 
                display: 'flex', 
                flexDirection: 'column', 
                alignItems: 'center', 
                justifyContent: 'center',
                minHeight: '200px'
              }}
              onClick={() => setShowAddLocalModal(true)}
              hoverable
            >
              <PlusOutlined style={{ fontSize: '32px', color: '#52c41a', marginBottom: '16px' }} />
              <Title level={4} style={{ margin: 0, marginBottom: '8px', color: '#52c41a' }}>
                Add Local LLM
              </Title>
              <Text type="secondary" style={{ textAlign: 'center' }}>
                Configure a custom local LLM endpoint with cURL or manual setup
              </Text>
            </Card>
          </Col>
        </Row>
      </div>
      
      {/* Add Local LLM Modal */}
      <Modal
        title="Add Custom Local LLM"
        open={showAddLocalModal}
        onCancel={() => setShowAddLocalModal(false)}
        onOk={() => addLocalForm.validateFields().then(addCustomLocalLLM)}
        okText="Add LLM"
        cancelText="Cancel"
        width={600}
      >
        <Form
          form={addLocalForm}
          layout="vertical"
          requiredMark={false}
        >
          <Form.Item
            name="name"
            label="LLM Name"
            rules={[{ required: true, message: 'Please enter a name for your LLM' }]}
          >
            <Input placeholder="e.g., My Custom Llama Model" />
          </Form.Item>
          
          <Form.Item
            name="configType"
            label="Configuration Type"
            rules={[{ required: true, message: 'Please select configuration type' }]}
            initialValue="manual"
          >
            <Select>
              <Select.Option value="manual">Manual Configuration</Select.Option>
              <Select.Option value="curl">cURL Command</Select.Option>
            </Select>
          </Form.Item>
          
          <Form.Item shouldUpdate={(prev, curr) => prev.configType !== curr.configType}>
            {({ getFieldValue }) => {
              const configType = getFieldValue('configType');
              
              if (configType === 'curl') {
                return (
                  <Form.Item
                    name="curlCommand"
                    label="cURL Command"
                    rules={[{ required: true, message: 'Please enter your cURL command' }]}
                  >
                    <Input.TextArea
                      placeholder="curl -X POST http://localhost:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{...}'"
                      rows={4}
                    />
                  </Form.Item>
                );
              } else {
                return (
                  <>
                    <Form.Item
                      name="baseUrl"
                      label="Base URL"
                      rules={[{ required: true, message: 'Please enter the base URL' }]}
                    >
                      <Input placeholder="http://localhost:8080/v1/chat/completions" />
                    </Form.Item>
                    
                    <Form.Item
                      name="httpMethod"
                      label="HTTP Method"
                      rules={[{ required: true, message: 'Please select HTTP method' }]}
                      initialValue="POST"
                    >
                      <Select>
                        <Select.Option value="POST">POST</Select.Option>
                        <Select.Option value="GET">GET</Select.Option>
                        <Select.Option value="PUT">PUT</Select.Option>
                      </Select>
                    </Form.Item>
                    
                    <Form.Item
                      name="requestBody"
                      label="Request Body Template (JSON)"
                      rules={[{ required: true, message: 'Please enter the request body template' }]}
                    >
                      <Input.TextArea
                        placeholder='{"model": "your-model", "messages": [{"role": "user", "content": "{{prompt}}"}]}'
                        rows={4}
                      />
                    </Form.Item>
                  </>
                );
              }
            }}
          </Form.Item>
          
          <Form.Item
            name="apiKey"
            label="API Key (Optional)"
          >
            <Input.Password placeholder="Enter API key if required by your local LLM" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default AIProvidersPage;
