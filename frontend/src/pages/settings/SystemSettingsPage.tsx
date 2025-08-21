import React, { useState } from 'react';
import { Card, Form, Select, Switch, Button, Typography, Space, message, InputNumber, Alert, Progress, Row, Col } from 'antd';
import { DesktopOutlined, SaveOutlined, ReloadOutlined, DatabaseOutlined, SettingOutlined, MonitorOutlined, UserOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;

const SystemSettingsPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [systemStats] = useState({
    uptime: '15 days, 4 hours',
    cpuUsage: 45,
    memoryUsage: 67,
    diskUsage: 23,
    activeUsers: 42,
    totalRequests: 15642
  });

  const handleSave = async (values: any) => {
    setLoading(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 1000));
      message.success('System settings saved successfully');
    } catch (error) {
      message.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleSystemRestart = () => {
    message.info('System restart scheduled for maintenance window');
  };

  return (
    <div style={{ padding: '24px', height: '100%' }}>
      <div style={{ marginBottom: '32px', padding: '0 8px' }}>
        <Title level={2} style={{ marginBottom: '8px', color: '#1f1f1f' }}>
          <DesktopOutlined style={{ marginRight: '12px', color: '#1890ff' }} /> 
          System Settings
        </Title>
        <Text type="secondary" style={{ fontSize: '16px' }}>
          Configure system-level settings and monitor performance
        </Text>
      </div>

      <Alert
        message="Administrator Access Required"
        description="These settings affect the entire system. Use with caution and ensure you have proper backups."
        type="error"
        showIcon
        style={{ marginBottom: '24px', borderRadius: '8px' }}
      />

      <Row gutter={[24, 24]}>
        {/* Performance Settings */}
        <Col xs={24} lg={8}>
          <Card 
            title={
              <Space>
                <MonitorOutlined style={{ color: '#52c41a' }} />
                Performance
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                maxUsers: 100,
                requestTimeout: 30,
                enableCaching: true,
              }}
            >
              <Form.Item
                label="Max Concurrent Users"
                name="maxUsers"
              >
                <InputNumber min={10} max={1000} size="large" style={{ width: '100%' }} />
              </Form.Item>

              <Form.Item
                label="Request Timeout (seconds)"
                name="requestTimeout"
              >
                <InputNumber min={10} max={300} size="large" style={{ width: '100%' }} />
              </Form.Item>

              <Form.Item
                label="Enable System Caching"
                name="enableCaching"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>System-wide caching</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Improves performance</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* Logging & Monitoring */}
        <Col xs={24} lg={8}>
          <Card 
            title={
              <Space>
                <SettingOutlined style={{ color: '#fa8c16' }} />
                Logging & Monitoring
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                logLevel: 'info',
                enableMetrics: true,
              }}
            >
              <Form.Item
                label="Log Level"
                name="logLevel"
              >
                <Select size="large">
                  <Select.Option value="error">Error Only</Select.Option>
                  <Select.Option value="warn">Warning & Error</Select.Option>
                  <Select.Option value="info">Info, Warning & Error</Select.Option>
                  <Select.Option value="debug">Debug (Verbose)</Select.Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="Enable Metrics Collection"
                name="enableMetrics"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Collect system metrics</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>For monitoring & analytics</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* User Management */}
        <Col xs={24} lg={8}>
          <Card 
            title={
              <Space>
                <UserOutlined style={{ color: '#722ed1' }} />
                User Management
              </Space>
            }
            style={{ height: '100%', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Form
              form={form}
              layout="vertical"
              initialValues={{
                allowRegistration: true,
                maintenanceMode: false,
              }}
            >
              <Form.Item
                label="Allow User Registration"
                name="allowRegistration"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Public registration</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Allow new user signups</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>

              <Form.Item
                label="Maintenance Mode"
                name="maintenanceMode"
                valuePropName="checked"
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div>
                    <Text>Maintenance mode</Text>
                    <br />
                    <Text type="secondary" style={{ fontSize: '12px' }}>Temporarily disable access</Text>
                  </div>
                  <Switch />
                </div>
              </Form.Item>
            </Form>
          </Card>
        </Col>

        {/* System Status */}
        <Col xs={24} xl={16}>
          <Card 
            title={
              <Space>
                <DatabaseOutlined style={{ color: '#1890ff' }} />
                System Status
              </Space>
            }
            style={{ borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Row gutter={[24, 24]}>
              <Col xs={24} md={12}>
                <Space direction="vertical" style={{ width: '100%' }} size="large">
                  <div style={{ textAlign: 'center', padding: '16px', background: '#f9f9f9', borderRadius: '6px' }}>
                    <Text strong style={{ fontSize: '16px' }}>System Uptime</Text>
                    <div style={{ fontSize: '24px', color: '#1890ff', marginTop: '8px' }}>{systemStats.uptime}</div>
                  </div>

                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <Text>CPU Usage</Text>
                      <Text strong>{systemStats.cpuUsage}%</Text>
                    </div>
                    <Progress percent={systemStats.cpuUsage} status="normal" strokeWidth={12} />
                  </div>

                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <Text>Memory Usage</Text>
                      <Text strong>{systemStats.memoryUsage}%</Text>
                    </div>
                    <Progress 
                      percent={systemStats.memoryUsage} 
                      status={systemStats.memoryUsage > 80 ? "exception" : "normal"} 
                      strokeWidth={12}
                    />
                  </div>

                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                      <Text>Disk Usage</Text>
                      <Text strong>{systemStats.diskUsage}%</Text>
                    </div>
                    <Progress percent={systemStats.diskUsage} status="normal" strokeWidth={12} />
                  </div>
                </Space>
              </Col>
              <Col xs={24} md={12}>
                <Space direction="vertical" style={{ width: '100%' }} size="large">
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                    <div style={{ textAlign: 'center', padding: '16px', background: '#f0f9ff', borderRadius: '6px', border: '1px solid #e6f7ff' }}>
                      <Text type="secondary">Active Users</Text>
                      <div style={{ fontSize: '32px', color: '#1890ff', fontWeight: 'bold' }}>{systemStats.activeUsers}</div>
                    </div>
                    <div style={{ textAlign: 'center', padding: '16px', background: '#f6ffed', borderRadius: '6px', border: '1px solid #d9f7be' }}>
                      <Text type="secondary">Total Requests</Text>
                      <div style={{ fontSize: '24px', color: '#52c41a', fontWeight: 'bold' }}>{systemStats.totalRequests.toLocaleString()}</div>
                    </div>
                  </div>
                  
                  <Button 
                    type="primary" 
                    size="large"
                    block 
                    icon={<DatabaseOutlined />}
                    style={{ height: '48px', fontSize: '16px', borderRadius: '6px', marginTop: '24px' }}
                  >
                    Database Health Check
                  </Button>
                </Space>
              </Col>
            </Row>
          </Card>
        </Col>

        {/* Quick Actions */}
        <Col xs={24} xl={8}>
          <Card 
            title="Quick Actions"
            style={{ borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
          >
            <Space direction="vertical" style={{ width: '100%' }} size="large">
              <Button
                type="primary"
                size="large"
                block
                onClick={() => {
                  form.validateFields().then(values => {
                    handleSave(values);
                  });
                }}
                loading={loading}
                icon={<SaveOutlined />}
                style={{ height: '48px', fontSize: '16px', borderRadius: '6px' }}
              >
                Save Settings
              </Button>
              
              <Button
                size="large"
                block
                icon={<ReloadOutlined />}
                onClick={handleSystemRestart}
                style={{ height: '48px', fontSize: '16px', borderRadius: '6px' }}
              >
                Schedule Restart
              </Button>

              <div style={{ marginTop: '24px', padding: '16px', background: '#fffbe6', borderRadius: '6px', border: '1px solid #ffe58f' }}>
                <Text strong style={{ color: '#d4b106' }}>⚠️ System Health</Text>
                <div style={{ marginTop: '8px' }}>
                  <Text style={{ fontSize: '12px' }}>All systems operational</Text>
                </div>
              </div>
            </Space>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default SystemSettingsPage;
