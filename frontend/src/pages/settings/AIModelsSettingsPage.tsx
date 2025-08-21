import React, { useState } from 'react';
import { Card, Form, Select, Slider, Switch, Button, Typography, Space, message, InputNumber, Alert, Row, Col } from 'antd';
import { RobotOutlined, SaveOutlined, ApiOutlined, SettingOutlined, ThunderboltOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;

const AIModelsSettingsPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSave = async (values: any) => {
    setLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 1000));
      message.success('AI model settings saved successfully');
    } catch (error) {
      message.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '24px', height: '100%' }}>
      <div style={{ marginBottom: '32px', padding: '0 8px' }}>
        <Title level={2} style={{ marginBottom: '8px', color: '#1f1f1f' }}>
          <RobotOutlined style={{ marginRight: '12px', color: '#1890ff' }} /> 
          AI Models Settings
        </Title>
        <Text type="secondary" style={{ fontSize: '16px' }}>
          Configure AI model preferences and generation parameters
        </Text>
      </div>

      <Alert
        message="AI Model Configuration"
        description="These settings affect how AI generates test cases and other content. Adjust carefully as changes may impact quality."
        type="info"
        showIcon
        style={{ marginBottom: '24px', borderRadius: '8px' }}
      />

      <Row gutter={[24, 24]}>
        {/* Provider Configuration */}
        <Col xs={24} xl={8}>
          <Card 
            title={
              <Space>
                <ApiOutlined style={{ color: '#1890ff' }} />
                Provider Configuration
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                defaultProvider: 'openai',
                defaultModel: 'gpt-4',
                enableFallback: true,
                fallbackProvider: 'anthropic',
              }}
            >
              <Form.Item
                label="Primary AI Provider"
                name="defaultProvider"
                rules={[{ required: true, message: 'Please select a provider' }]}
              >
                <Select size="large">
                  <Select.Option value="openai">OpenAI</Select.Option>
                  <Select.Option value="anthropic">Anthropic</Select.Option>
                  <Select.Option value="gemini">Google Gemini</Select.Option>
                  <Select.Option value="deepseek">DeepSeek</Select.Option>
                  <Select.Option value="local">Local LLMs</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="Default Model"
                name="defaultModel"
                rules={[{ required: true, message: 'Please select a model' }]}
              >
                <Select size="large">
                  <Select.Option value="gpt-4">GPT-4</Select.Option>
                  <Select.Option value="gpt-3.5-turbo">GPT-3.5 Turbo</Select.Option>
                  <Select.Option value="claude-3-sonnet">Claude 3 Sonnet</Select.Option>
                  <Select.Option value="claude-3-haiku">Claude 3 Haiku</Select.Option>
                  <Select.Option value="gemini-pro">Gemini Pro</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="Enable Fallback Provider"
                name="enableFallback"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Text>Automatically switch if primary fails</Text>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Fallback Provider"
                name="fallbackProvider"
                dependencies={['enableFallback']}
              >
                <Select size="large" disabled={!form.getFieldValue('enableFallback')}>
                  <Select.Option value="openai">OpenAI</Select.Option>
                  <Select.Option value="anthropic">Anthropic</Select.Option>
                  <Select.Option value="gemini">Google Gemini</Select.Option>
                  <Select.Option value="local">Local LLMs</Select.Option>
                </Select>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Generation Parameters */}
        <Col xs={24} xl={8}>
          <Card 
            title={
              <Space>
                <SettingOutlined style={{ color: '#52c41a' }} />
                Generation Parameters
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                temperature: 0.7,
                maxTokens: 2048,
              }}
            >
              <Form.Item
                label={`Temperature: ${form.getFieldValue('temperature') || 0.7}`}
                name="temperature"
                help="Controls randomness in AI responses"
              >
                <Slider
                  min={0}
                  max={2}
                  step={0.1}
                  marks={{
                    0: 'Focused',
                    1: 'Balanced',
                    2: 'Creative'
                  }}
                />
              </Form.Item>

              <Form.Item
                label="Max Tokens"
                name="maxTokens"
                help="Maximum tokens per generation request"
              >
                <InputNumber 
                  min={100} 
                  max={8192} 
                  size="large"
                  style={{ width: '100%' }} 
                />
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Performance Settings */}
        <Col xs={24} xl={8}>
          <Card 
            title={
              <Space>
                <ThunderboltOutlined style={{ color: '#fa8c16' }} />
                Performance
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                enableCaching: true,
                batchSize: 10,
              }}
            >
              <Form.Item
                label="Enable Response Caching"
                name="enableCaching"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Cache similar requests</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Improves performance & reduces costs</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Batch Size"
                name="batchSize"
                help="Number of test cases to generate in a single batch"
              >
                <InputNumber 
                  min={1} 
                  max={50} 
                  size="large"
                  style={{ width: '100%' }} 
                />
              </Form.Item>
            </Form>
          </Card>
        </Col>
      </Row>

      {/* Action Buttons */}
      <div style={{ marginTop: '32px', textAlign: 'center', padding: '0 8px' }}>
        <Space size="large">
          <Button
            type="primary"
            onClick={() => {
              form.validateFields().then(values => {
                handleSave(values);
              });
            }}
            loading={loading}
            icon={<SaveOutlined />}
            size="large"
            style={{ minWidth: '160px', height: '48px', fontSize: '16px', borderRadius: '6px' }}
          >
            Save Settings
          </Button>
          <Button 
            size="large" 
            style={{ minWidth: '160px', height: '48px', fontSize: '16px', borderRadius: '6px' }}
          >
            Test Configuration
          </Button>
        </Space>
      </div>
    </div>
  );
};

export default AIModelsSettingsPage;
