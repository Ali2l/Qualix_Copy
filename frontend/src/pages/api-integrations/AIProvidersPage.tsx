import React, { useState, useEffect, useMemo } from 'react';
import { Card, Form, Input, Button, Switch, message, Typography, Alert, Row, Col, Space, Tag } from 'antd';
import { RobotOutlined, CloudOutlined, DesktopOutlined, BulbOutlined } from '@ant-design/icons';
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
    },
    ollama: {
      name: 'Local LLM Models',
      enabled: false,
      apiKey: '',
      baseUrl: 'http://localhost:11434',
      model: 'llama3.2:latest',
      status: 'disconnected',
      description: 'Run models locally with Ollama',
      icon: '🦙',
      color: '#059669',
      category: 'local'
    }
  });

  const [loading, setLoading] = useState<Record<string, boolean>>({});
  const [hasExistingTokens, setHasExistingTokens] = useState<Record<string, boolean>>({});

  // Initialize forms for each provider
  const [openaiForm] = Form.useForm();
  const [geminiForm] = Form.useForm();
  const [deepseekForm] = Form.useForm();
  const [cohereForm] = Form.useForm();
  const [ollamaForm] = Form.useForm();

  const forms: Record<string, any> = useMemo(() => ({
    openai: openaiForm,
    gemini: geminiForm,
    deepseek: deepseekForm,
    cohere: cohereForm,
    ollama: ollamaForm
  }), [openaiForm, geminiForm, deepseekForm, cohereForm, ollamaForm]);

  // Load existing configurations on component mount
  useEffect(() => {
    const loadConfigurations = async () => {
      try {
        const result = await aiProvidersService.getAllConfigs();
        if (result.success && result.providers) {
          const updatedTokens: Record<string, boolean> = {};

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
                updatedTokens[providerId] = !!config.api_key;
              }
            });

            return updatedProviders;
          });

          setHasExistingTokens(updatedTokens);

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
    const provider = providers[providerId];
    if (!provider.apiKey && providerId !== 'ollama') {
      message.error('Please enter API key first');
      return;
    }

    setLoading(prev => ({ ...prev, [providerId]: true }));
    message.loading(`Testing ${provider.name} connection...`, 2);
    
    try {
      const result = await aiProvidersService.testConnection(
        providerId,
        provider.apiKey,
        provider.baseUrl
      );
      
      if (result.success) {
        // Store models in provider state
        const updatedProvider = { 
          ...provider, 
          status: 'connected' as const,
          availableModels: result.models || []
        };
        
        setProviders(prev => ({
          ...prev,
          [providerId]: updatedProvider
        }));
        
        message.destroy();
        message.success(`${provider.name} connected successfully. Found ${result.modelsCount || 0} models.`);
      } else {
        setProviders(prev => ({
          ...prev,
          [providerId]: { ...provider, status: 'error' }
        }));
        message.destroy();
        message.error(result.message);
      }
    } catch (error) {
      setProviders(prev => ({
        ...prev,
        [providerId]: { ...provider, status: 'error' }
      }));
      message.destroy();
      message.error(`Failed to connect to ${provider.name}: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setLoading(prev => ({ ...prev, [providerId]: false }));
    }
  };

  const handleProviderUpdate = async (providerId: string, field: string, value: any) => {
    // Handle toggle off (disconnect) - delete configuration from database
    if (field === 'enabled' && value === false) {
      setLoading(prev => ({ ...prev, [providerId]: true }));
      try {
        const result = await aiProvidersService.deleteConfig(providerId);
        if (result.success) {
          message.success(`${providers[providerId].name} integration disabled successfully`);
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
          // Clear the existing token flag
          setHasExistingTokens(prev => ({
            ...prev,
            [providerId]: false
          }));
          // Clear the form
          const form = forms[providerId];
          if (form) {
            form.resetFields();
          }
        } else {
          message.error(result.message || `Failed to disable ${providers[providerId].name} integration`);
        }
      } catch (error) {
        message.error(`Failed to disable ${providers[providerId].name} integration`);
      } finally {
        setLoading(prev => ({ ...prev, [providerId]: false }));
      }
      return;
    }
    
    // Handle other field updates
    setProviders(prev => ({
      ...prev,
      [providerId]: { ...prev[providerId], [field]: value }
    }));
  };

  const saveConfiguration = async (providerId: string) => {
    const provider = providers[providerId];
    if (provider.status !== 'connected') {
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
        availableModels: provider.availableModels || []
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

  // Filter providers by category
  const cloudProviders = Object.entries(providers).filter(([_, provider]) => provider.category === 'cloud');
  const localProviders = Object.entries(providers).filter(([_, provider]) => provider.category === 'local');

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
                      size="small"
                      checked={provider.enabled}
                      onChange={(enabled) => handleProviderUpdate(providerId, 'enabled', enabled)}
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
          {localProviders.map(([providerId, provider]) => (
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
                      size="small"
                      checked={provider.enabled}
                      onChange={(enabled) => handleProviderUpdate(providerId, 'enabled', enabled)}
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
                        rules={[{ required: false, message: 'API key optional for local providers' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input.Password
                          placeholder="Enter API key (optional for local providers)"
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
          
          {/* Popular Models Card */}
          <Col xs={24} sm={24} md={12} lg={12} xl={12}>
            <Card
              title={
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '4px 0'
                }}>
                  <Space size={8}>
                    <span style={{ fontSize: '16px', color: '#faad14' }}><BulbOutlined /></span>
                    <span style={{ fontSize: '14px', fontWeight: '600' }}>Popular Models</span>
                  </Space>
                </div>
              }
              style={{
                height: '100%',
                borderRadius: '8px',
                boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
                border: '1px solid #f0f0f0'
              }}
              size="small"
              bodyStyle={{ padding: '16px', fontSize: '12px' }}
            >
              <Space direction="vertical" size="small" style={{ width: '100%' }}>
                <Text strong style={{ color: '#fa8c16' }}>Code Generation:</Text>
                <Text style={{ fontSize: '12px' }}>• codellama, deepseek-coder</Text>
                <Text style={{ fontSize: '12px' }}>• starcoder, wizardcoder</Text>
                
                <Text strong style={{ color: '#fa8c16', marginTop: '12px', display: 'block' }}>General Purpose:</Text>
                <Text style={{ fontSize: '12px' }}>• llama3, mistral, gemma</Text>
                <Text style={{ fontSize: '12px' }}>• phi3, qwen2</Text>
                
                <Text strong style={{ color: '#fa8c16', marginTop: '12px', display: 'block' }}>Reasoning:</Text>
                <Text style={{ fontSize: '12px' }}>• mixtral, llama3-reasoning</Text>
              </Space>
            </Card>
          </Col>
        </Row>
      </div>
    </div>
  );
};

export default AIProvidersPage;
