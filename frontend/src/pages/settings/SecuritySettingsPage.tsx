import React, { useState } from 'react';
import { Card, Form, Input, Switch, Button, Typography, Space, message, InputNumber, Alert, Row, Col } from 'antd';
import { SecurityScanOutlined, SaveOutlined, KeyOutlined, LockOutlined, ClockCircleOutlined, AuditOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;

const SecuritySettingsPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSave = async (values: any) => {
    setLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 1000));
      message.success('Security settings saved successfully');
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
          <SecurityScanOutlined style={{ marginRight: '12px', color: '#1890ff' }} /> 
          Security & Privacy
        </Title>
        <Text type="secondary" style={{ fontSize: '16px' }}>
          Configure security policies and privacy settings for your organization
        </Text>
      </div>

      <Alert
        message="Security Configuration"
        description="These settings affect security across your entire organization. Changes may require users to re-authenticate."
        type="warning"
        showIcon
        style={{ marginBottom: '24px', borderRadius: '8px' }}
      />

      <Row gutter={[24, 24]}>
        {/* Password Policy */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <LockOutlined style={{ color: '#fa541c' }} />
                Password Policy
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                enforcePasswordPolicy: true,
                passwordMinLength: 8,
                passwordComplexity: true,
              }}
            >
              <Form.Item
                label="Enforce Password Policy"
                name="enforcePasswordPolicy"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Text>Enable password requirements</Text>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Minimum Password Length"
                name="passwordMinLength"
                dependencies={['enforcePasswordPolicy']}
              >
                <InputNumber 
                  min={6} 
                  max={32} 
                  size="large"
                  style={{ width: '100%' }}
                  disabled={!form.getFieldValue('enforcePasswordPolicy')}
                />
              </Form.Item>

              <Form.Item
                label="Require Password Complexity"
                name="passwordComplexity"
                valuePropName="checked"
                dependencies={['enforcePasswordPolicy']}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Complex passwords required</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Uppercase, lowercase, numbers, symbols</Text>
                  </div>
                  <Switch disabled={!form.getFieldValue('enforcePasswordPolicy')} />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Session Management */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <ClockCircleOutlined style={{ color: '#52c41a' }} />
                Session Management
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                sessionTimeout: 24,
                twoFactorAuth: false,
              }}
            >
              <Form.Item
                label="Session Timeout (hours)"
                name="sessionTimeout"
                help="Automatically log out users after inactivity"
              >
                <InputNumber 
                  min={1} 
                  max={168} 
                  size="large"
                  style={{ width: '100%' }} 
                />
              </Form.Item>

              <Form.Item
                label="Two-Factor Authentication"
                name="twoFactorAuth"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Require 2FA for all users</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Coming soon</Text>
                  </div>
                  <Switch disabled />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Audit & Compliance */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <AuditOutlined style={{ color: '#722ed1' }} />
                Audit & Compliance
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                auditLogging: true,
                dataRetention: 365,
              }}
            >
              <Form.Item
                label="Enable Audit Logging"
                name="auditLogging"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Log all user actions</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>For security auditing</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Data Retention Period (days)"
                name="dataRetention"
                help="How long to keep deleted data before permanent removal"
              >
                <InputNumber 
                  min={30} 
                  max={2555} 
                  size="large"
                  style={{ width: '100%' }} 
                />
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* API & Access Control */}
        <Col xs={24} lg={12}>
          <Card 
            title={
              <Space>
                <KeyOutlined style={{ color: '#1890ff' }} />
                API & Access Control
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                allowApiAccess: true,
                ipWhitelist: '',
                allowDownloads: true,
              }}
            >
              <Form.Item
                label="Allow API Access"
                name="allowApiAccess"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Enable API access</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>For integrations & automation</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="IP Whitelist"
                name="ipWhitelist"
                help="Restrict access to specific IP addresses"
              >
                <Input.TextArea
                  placeholder="192.168.1.0/24, 10.0.0.1"
                  rows={2}
                  size="large"
                />
              </Form.Item>

              <Form.Item
                label="Allow Data Downloads"
                name="allowDownloads"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Enable data downloads</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Test cases & reports</Text>
                  </div>
                  <Switch />
                </div>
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
            icon={<KeyOutlined />}
            style={{ minWidth: '160px', height: '48px', fontSize: '16px', borderRadius: '6px' }}
          >
            Generate API Key
          </Button>
        </Space>
      </div>
    </div>
  );
};

export default SecuritySettingsPage;
