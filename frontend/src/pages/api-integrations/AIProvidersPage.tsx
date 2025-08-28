import React, { useState } from 'react';
import { Card, Form, Input, Button, Switch, message, Typography, Alert, Row, Col, Space, Tag } from 'antd';
import { RobotOutlined, CloudOutlined, DesktopOutlined, ApiOutlined, BulbOutlined } from '@ant-design/icons';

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
}

const AIProvidersPage: React.FC = () => {
  const [providers, setProviders] = useState<Record<string, AIProvider>>({
    openai: { 
      name: 'OpenAI', 
      enabled: false, 
      apiKey: '', 
      model: 'gpt-4',
      status: 'disconnected',
      description: 'Advanced language models including GPT-4 and GPT-3.5',
      icon: <BulbOutlined />,
      color: '#1890ff',
      category: 'cloud'
    },
    anthropic: { 
      name: 'Anthropic', 
      enabled: false, 
      apiKey: '', 
      model: 'claude-3-sonnet',
      status: 'disconnected',
      description: 'Claude AI models for advanced reasoning and coding',
      icon: <ApiOutlined />,
      color: '#722ed1',
      category: 'cloud'
    },
    gemini: { 
      name: 'Google Gemini', 
      enabled: false, 
      apiKey: '', 
      model: 'gemini-pro',
      status: 'disconnected',
      description: 'Google\'s multimodal AI models',
      icon: <CloudOutlined />,
      color: '#13c2c2',
      category: 'cloud'
    },
    deepseek: { 
      name: 'DeepSeek', 
      enabled: false, 
      apiKey: '', 
      baseUrl: 'https://api.deepseek.com',
      status: 'disconnected',
      description: 'Specialized coding and reasoning models',
      icon: <ApiOutlined />,
      color: '#fa8c16',
      category: 'cloud'
    },
    stability: { 
      name: 'Stability AI', 
      enabled: false, 
      apiKey: '',
      status: 'disconnected',
      description: 'Image generation and visual AI models',
      icon: <BulbOutlined />,
      color: '#eb2f96',
      category: 'cloud'
    },
    ollama: { 
      name: 'Ollama (Local)', 
      enabled: false, 
      apiKey: '', 
      baseUrl: 'http://localhost:11434',
      status: 'disconnected',
      description: 'Run large language models locally',
      icon: <DesktopOutlined />,
      color: '#52c41a',
      category: 'local'
    }
  });

  const [loading, setLoading] = useState<Record<string, boolean>>({});
  
  // Initialize forms for each provider
  const [openaiForm] = Form.useForm();
  const [anthropicForm] = Form.useForm();
  const [geminiForm] = Form.useForm();
  const [deepseekForm] = Form.useForm();
  const [stabilityForm] = Form.useForm();
  const [ollamaForm] = Form.useForm();
  
  const forms: Record<string, any> = {
    openai: openaiForm,
    anthropic: anthropicForm,
    gemini: geminiForm,
    deepseek: deepseekForm,
    stability: stabilityForm,
    ollama: ollamaForm
  };

  // Mock connection test
  const testConnection = async (providerId: string) => {
    const provider = providers[providerId];
    if (!provider.apiKey && providerId !== 'ollama') {
      message.error('Please enter API key first');
      return;
    }

    setLoading({ ...loading, [providerId]: true });
    
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Mock success/failure
      const success = Math.random() > 0.3; // 70% success rate for demo
      
      if (success) {
        message.success(`${provider.name} connection successful!`);
        setProviders({
          ...providers,
          [providerId]: { ...provider, status: 'connected' }
        });
      } else {
        message.error(`${provider.name} connection failed`);
        setProviders({
          ...providers,
          [providerId]: { ...provider, status: 'error' }
        });
      }
    } catch (error) {
      message.error(`Failed to test ${provider.name} connection`);
      setProviders({
        ...providers,
        [providerId]: { ...provider, status: 'error' }
      });
    } finally {
      setLoading({ ...loading, [providerId]: false });
    }
  };

  const handleProviderUpdate = (providerId: string, field: string, value: any) => {
    setProviders({
      ...providers,
      [providerId]: { ...providers[providerId], [field]: value }
    });
  };

  const saveConfiguration = async (providerId: string) => {
    setLoading({ ...loading, [providerId]: true });
    
    try {
      // Simulate save API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      message.success(`${providers[providerId].name} configuration saved successfully`);
    } catch (error) {
      message.error('Failed to save configuration');
    } finally {
      setLoading({ ...loading, [providerId]: false });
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
                        />
                      </Form.Item>
                      
                      {provider.baseUrl !== undefined && (
                        <Form.Item 
                          label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                          name="baseUrl"
                          style={{ marginBottom: '16px' }}
                        >
                          <Input
                            placeholder="Enter base URL"
                          />
                        </Form.Item>
                      )}
                      
                      {provider.model && (
                        <Form.Item 
                          label={<span style={{fontSize: '14px', fontWeight: '500'}}>Default Model</span>}
                          name="model"
                          style={{ marginBottom: '16px' }}
                        >
                          <Input
                            placeholder="Enter model name"
                          />
                        </Form.Item>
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
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Base URL</span>}
                        name="baseUrl"
                        rules={[{ required: true, message: 'Please enter base URL' }]}
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="http://localhost:11434"
                        />
                      </Form.Item>
                      
                      <Form.Item 
                        label={<span style={{fontSize: '14px', fontWeight: '500'}}>Default Model</span>}
                        name="model"
                        style={{ marginBottom: '16px' }}
                      >
                        <Input
                          placeholder="llama3.2:latest"
                        />
                      </Form.Item>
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
