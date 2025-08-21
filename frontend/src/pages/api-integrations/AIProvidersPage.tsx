import React, { useState } from 'react';
import { Card, Tabs, Form, Input, Button, Switch, Alert, Space, Typography, Divider } from 'antd';
import { RobotOutlined, KeyOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;
const { TabPane } = Tabs;

interface AIProvider {
  name: string;
  enabled: boolean;
  apiKey: string;
  baseUrl?: string;
  model?: string;
}

const AIProvidersPage: React.FC = () => {
  const [providers, setProviders] = useState<Record<string, AIProvider>>({
    openai: { name: 'OpenAI', enabled: false, apiKey: '', model: 'gpt-4' },
    anthropic: { name: 'Anthropic', enabled: false, apiKey: '', model: 'claude-3-sonnet' },
    gemini: { name: 'Google Gemini', enabled: false, apiKey: '', model: 'gemini-pro' },
    deepseek: { name: 'DeepSeek', enabled: false, apiKey: '', baseUrl: 'https://api.deepseek.com' },
    stability: { name: 'Stability AI', enabled: false, apiKey: '' },
    local: { name: 'Local LLMs', enabled: false, apiKey: '', baseUrl: 'http://localhost:11434' }
  });

  const [loading, setLoading] = useState<Record<string, boolean>>({});

  const handleProviderUpdate = async (providerId: string, values: Partial<AIProvider>) => {
    setLoading({ ...loading, [providerId]: true });
    
    // Mock API call
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    setProviders({
      ...providers,
      [providerId]: { ...providers[providerId], ...values }
    });
    
    setLoading({ ...loading, [providerId]: false });
  };

  const ProviderCard: React.FC<{ providerId: string; provider: AIProvider }> = ({ providerId, provider }) => (
    <Card style={{ marginBottom: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <Title level={4} style={{ margin: 0 }}>{provider.name}</Title>
        <Switch
          checked={provider.enabled}
          onChange={(enabled) => handleProviderUpdate(providerId, { enabled })}
          loading={loading[providerId]}
        />
      </div>
      
      {provider.enabled && (
        <Form layout="vertical">
          <Form.Item label="API Key" required>
            <Input.Password
              placeholder="Enter API key"
              value={provider.apiKey}
              onChange={(e) => handleProviderUpdate(providerId, { apiKey: e.target.value })}
              prefix={<KeyOutlined />}
            />
          </Form.Item>
          
          {provider.baseUrl !== undefined && (
            <Form.Item label="Base URL">
              <Input
                placeholder="Enter base URL"
                value={provider.baseUrl}
                onChange={(e) => handleProviderUpdate(providerId, { baseUrl: e.target.value })}
              />
            </Form.Item>
          )}
          
          {provider.model && (
            <Form.Item label="Model">
              <Input
                placeholder="Enter model name"
                value={provider.model}
                onChange={(e) => handleProviderUpdate(providerId, { model: e.target.value })}
              />
            </Form.Item>
          )}
          
          <Button type="primary" loading={loading[providerId]}>
            Test Connection
          </Button>
        </Form>
      )}
    </Card>
  );

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px' }}>
        <Title level={2}>
          <RobotOutlined /> AI Providers
        </Title>
        <Text type="secondary">
          Configure AI providers for test case generation and other AI-powered features
        </Text>
      </div>

      <Alert
        message="Security Notice"
        description="API keys are encrypted and stored securely. Never share your API keys with unauthorized users."
        type="info"
        showIcon
        style={{ marginBottom: '24px' }}
      />

      <Tabs defaultActiveKey="cloud" type="card">
        <TabPane tab="Cloud Providers" key="cloud">
          <ProviderCard providerId="openai" provider={providers.openai} />
          <ProviderCard providerId="anthropic" provider={providers.anthropic} />
          <ProviderCard providerId="gemini" provider={providers.gemini} />
          <ProviderCard providerId="deepseek" provider={providers.deepseek} />
          <ProviderCard providerId="stability" provider={providers.stability} />
        </TabPane>
        
        <TabPane tab="Local & Self-Hosted" key="local">
          <ProviderCard providerId="local" provider={providers.local} />
          
          <Card title="Setup Instructions" style={{ marginTop: '16px' }}>
            <Text>
              To use local LLMs, you need to have Ollama or similar software running locally.
              <br />
              Default endpoint: <Text code>http://localhost:11434</Text>
            </Text>
            <Divider />
            <Space direction="vertical">
              <Text strong>Popular Local Models:</Text>
              <Text>• llama2, llama3, codellama</Text>
              <Text>• mistral, mixtral</Text>
              <Text>• deepseek-coder</Text>
            </Space>
          </Card>
        </TabPane>
      </Tabs>
    </div>
  );
};

export default AIProvidersPage;
