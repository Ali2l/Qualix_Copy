import React, { useState } from 'react';
import { Form, Input, Button, Card, Space, Typography, Alert, Switch, Row, Col, message } from 'antd';
import { ArrowLeftOutlined, PlusOutlined, UserOutlined, BuildOutlined, SettingOutlined, LockOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../../services/api';

const { Title } = Typography;
const { TextArea } = Input;

interface CreateTenantForm {
  // Tenant Information
  name: string;
  slug: string;
  description?: string;
  
  // Admin User Information
  initial_admin_name: string;
  initial_admin_email: string;
  password: string;
  
  // Options
  sendWelcomeEmail: boolean;
  enableAnalytics: boolean;
  logo_url?: string;
}

const CreateTenantPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (values: CreateTenantForm) => {
    setLoading(true);
    try {
      await apiClient.post('/api/v1/admin/tenants/', values);
      message.success('Tenant created successfully!');
      navigate('/tenant-management/list');
    } catch (error) {
      console.error('Error creating tenant:', error);
      message.error('Failed to create tenant. Please try again.');
    } finally {
      setLoading(false);
    }
  };


  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Button 
          icon={<ArrowLeftOutlined />} 
          onClick={() => navigate('/tenant-management/list')}
        >
          Back to Tenants
        </Button>
        <div>
          <Title level={2} style={{ margin: 0 }}>Create New Tenant</Title>
          <p style={{ margin: '4px 0 0 0', color: '#666' }}>
            Set up a new tenant with organization details and admin user
          </p>
        </div>
      </div>

      <Alert
        message="Tenant Creation"
        description="Creating a new tenant will provision a dedicated database, set up the initial admin user in Firebase, and enable tenant access via the generated URLs."
        type="info"
        showIcon
        style={{ marginBottom: '24px' }}
      />

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        initialValues={{
          sendWelcomeEmail: true,
          enableAnalytics: true
        }}
      >
        <Card 
          title={
            <Space>
              <BuildOutlined />
              <span>Organization Information</span>
            </Space>
          }
          style={{ marginBottom: '24px' }}
          headStyle={{ background: '#f0f9ff', borderBottom: '1px solid #e0f2fe' }}
        >
          <Row gutter={[24, 16]}>
            <Col xs={24} md={12}>
              <Form.Item
                name="name"
                label="Organization Name"
                rules={[{ required: true, message: 'Please enter the organization name' }]}
              >
                <Input 
                  placeholder="e.g. Acme Corporation" 
                  size="large"
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item
                name="slug"
                label="Subdomain"
                rules={[
                  { required: true, message: 'Please enter a subdomain' },
                  { pattern: /^[a-z0-9-]+$/, message: 'Subdomain can only contain lowercase letters, numbers, and hyphens' }
                ]}
              >
                <Input 
                  placeholder="acme" 
                  addonAfter=".qualix.com"
                  size="large"
                />
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                name="description"
                label="Description (Optional)"
              >
                <TextArea 
                  placeholder="Brief description of the organization and its purpose"
                  rows={3}
                  showCount
                  maxLength={500}
                />
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                name="logo_url"
                label="Logo URL (Optional)"
              >
                <Input placeholder="https://example.com/logo.png" />
              </Form.Item>
            </Col>
          </Row>
        </Card>

        <Card 
          title={
            <Space>
              <UserOutlined />
              <span>Admin User Information</span>
            </Space>
          }
          style={{ marginBottom: '24px' }}
          headStyle={{ background: '#f6ffed', borderBottom: '1px solid #d9f7be' }}
        >
          <Row gutter={[24, 16]}>
            <Col xs={24} md={12}>
              <Form.Item
                name="initial_admin_name"
                label="Admin Full Name"
                rules={[{ required: true, message: 'Please enter the admin name' }]}
              >
                <Input 
                  placeholder="John Doe" 
                  size="large"
                  prefix={<UserOutlined />}
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item
                name="initial_admin_email"
                label="Admin Email"
                rules={[
                  { required: true, message: 'Please enter the admin email' },
                  { type: 'email', message: 'Please enter a valid email address' }
                ]}
              >
                <Input 
                  placeholder="admin@acme.com" 
                  size="large"
                  prefix={<UserOutlined />}
                />
              </Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item
                name="password"
                label="Initial Admin Password"
                rules={[
                  { required: true, message: 'Please enter an initial password' },
                  { min: 8, message: 'Password must be at least 8 characters long' }
                ]}
              >
                <Input.Password 
                  placeholder="Enter secure password (min. 8 characters)" 
                  size="large"
                  prefix={<LockOutlined />}
                />
              </Form.Item>
              <div style={{ fontSize: '12px', color: '#666', marginTop: '-16px', marginBottom: '16px' }}>
                💡 The admin will be forced to change this password on first login
              </div>
            </Col>
          </Row>
        </Card>


        <Card 
          title={
            <Space>
              <SettingOutlined />
              <span>Configuration Options</span>
            </Space>
          }
          style={{ marginBottom: '32px' }}
          headStyle={{ background: '#fff7e6', borderBottom: '1px solid #ffd591' }}
        >
          <Row gutter={[24, 16]}>
            <Col xs={24} md={12}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <Form.Item
                  name="sendWelcomeEmail"
                  valuePropName="checked"
                  style={{ margin: 0 }}
                >
                  <Switch size="default" />
                </Form.Item>
                <div>
                  <div style={{ fontWeight: 500 }}>Send Welcome Email</div>
                  <div style={{ fontSize: '12px', color: '#666' }}>Send onboarding email to admin</div>
                </div>
              </div>
            </Col>
            <Col xs={24} md={12}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <Form.Item
                  name="enableAnalytics"
                  valuePropName="checked"
                  style={{ margin: 0 }}
                >
                  <Switch size="default" />
                </Form.Item>
                <div>
                  <div style={{ fontWeight: 500 }}>Enable Analytics</div>
                  <div style={{ fontSize: '12px', color: '#666' }}>Track usage and performance metrics</div>
                </div>
              </div>
            </Col>
          </Row>
        </Card>

        <div style={{ textAlign: 'center', paddingTop: '16px', borderTop: '1px solid #f0f0f0' }}>
          <Space size="large">
            <Button 
              size="large"
              onClick={() => navigate('/tenant-management/list')}
            >
              Cancel
            </Button>
            <Button 
              type="primary" 
              size="large"
              htmlType="submit" 
              loading={loading}
              icon={<PlusOutlined />}
              style={{ minWidth: '160px' }}
            >
              {loading ? 'Creating...' : 'Create Tenant'}
            </Button>
          </Space>
        </div>
      </Form>
    </div>
  );
};

export default CreateTenantPage;
