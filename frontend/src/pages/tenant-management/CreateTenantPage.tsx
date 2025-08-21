import React, { useState } from 'react';
import { Form, Input, Select, Button, Card, message, Space, Typography, Alert, Switch } from 'antd';
import { TeamOutlined, GlobalOutlined, MailOutlined, UserOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

const { Title, Text } = Typography;

interface CreateTenantForm {
  name: string;
  subdomain: string;
  adminEmail: string;
  adminName: string;
  plan: 'basic' | 'pro' | 'enterprise';
  maxUsers: number;
  features: string[];
  sendWelcomeEmail: boolean;
  status: 'active' | 'inactive';
}

const CreateTenantPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (values: CreateTenantForm) => {
    setLoading(true);
    try {
      // Mock API call - replace with actual API
      console.log('Creating tenant:', values);
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      message.success(`Tenant "${values.name}" created successfully! ${values.sendWelcomeEmail ? 'Welcome email sent to admin.' : ''}`);
      
      // Navigate to tenant list
      navigate('/tenant-management-new/list');
    } catch (error) {
      message.error('Failed to create tenant');
    } finally {
      setLoading(false);
    }
  };

  const validateSubdomain = (rule: any, value: string) => {
    if (value && !/^[a-z0-9-]+$/.test(value)) {
      return Promise.reject('Subdomain can only contain lowercase letters, numbers, and hyphens');
    }
    if (value && (value.startsWith('-') || value.endsWith('-'))) {
      return Promise.reject('Subdomain cannot start or end with a hyphen');
    }
    return Promise.resolve();
  };

  const planFeatures = {
    basic: ['Up to 10 users', 'Basic test generation', 'Email support', 'Standard storage'],
    pro: ['Up to 50 users', 'Advanced AI models', 'Priority support', 'Enhanced storage', 'API access'],
    enterprise: ['Unlimited users', 'Custom AI models', '24/7 support', 'Unlimited storage', 'Advanced API', 'Custom integrations', 'White-label options']
  };

  const maxUsersLimits = {
    basic: 10,
    pro: 50,
    enterprise: 1000
  };

  return (
    <div style={{ padding: '24px', maxWidth: '800px', margin: '0 auto' }}>
      <Card>
        <div style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ margin: 0 }}>
            <TeamOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
            Create New Tenant
          </Title>
          <p style={{ margin: '8px 0 0 0', color: '#666' }}>
            Set up a new tenant organization with admin user and configuration
          </p>
        </div>

        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          autoComplete="off"
          requiredMark={false}
          initialValues={{
            status: 'active',
            sendWelcomeEmail: true,
            plan: 'basic',
            maxUsers: 10,
            features: []
          }}
        >
          <Alert
            message="Tenant Setup"
            description="A tenant represents an organization with its own isolated environment. Each tenant will have its own subdomain and admin user."
            type="info"
            showIcon
            style={{ marginBottom: '24px' }}
          />

          {/* Tenant Basic Info */}
          <div style={{ marginBottom: '32px' }}>
            <Title level={4} style={{ marginBottom: '16px', color: '#1f1f1f' }}>
              Tenant Information
            </Title>
            
            <Form.Item
              label="Organization Name"
              name="name"
              rules={[
                { required: true, message: 'Please enter the organization name' },
                { min: 2, message: 'Name must be at least 2 characters' }
              ]}
            >
              <Input
                prefix={<TeamOutlined />}
                placeholder="e.g., Acme Corporation"
                size="large"
              />
            </Form.Item>

            <Form.Item
              label="Subdomain"
              name="subdomain"
              rules={[
                { required: true, message: 'Please enter a subdomain' },
                { min: 3, message: 'Subdomain must be at least 3 characters' },
                { validator: validateSubdomain }
              ]}
              help="This will be used as: subdomain.qualix.com"
            >
              <Input
                prefix={<GlobalOutlined />}
                placeholder="e.g., acme"
                size="large"
                addonAfter=".qualix.com"
              />
            </Form.Item>
          </div>

          {/* Admin User Info */}
          <div style={{ marginBottom: '32px' }}>
            <Title level={4} style={{ marginBottom: '16px', color: '#1f1f1f' }}>
              Tenant Administrator
            </Title>
            
            <Form.Item
              label="Admin Full Name"
              name="adminName"
              rules={[
                { required: true, message: 'Please enter the admin\'s full name' },
                { min: 2, message: 'Name must be at least 2 characters' }
              ]}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="Enter admin's full name"
                size="large"
              />
            </Form.Item>

            <Form.Item
              label="Admin Email"
              name="adminEmail"
              rules={[
                { required: true, message: 'Please enter the admin email address' },
                { type: 'email', message: 'Please enter a valid email address' }
              ]}
            >
              <Input
                prefix={<MailOutlined />}
                placeholder="Enter admin email address"
                size="large"
              />
            </Form.Item>
          </div>

          {/* Plan & Configuration */}
          <div style={{ marginBottom: '32px' }}>
            <Title level={4} style={{ marginBottom: '16px', color: '#1f1f1f' }}>
              Plan & Configuration
            </Title>
            
            <Form.Item
              label="Subscription Plan"
              name="plan"
              rules={[{ required: true, message: 'Please select a plan' }]}
            >
              <Select 
                placeholder="Select subscription plan" 
                size="large"
                onChange={(value) => {
                  form.setFieldsValue({ maxUsers: maxUsersLimits[value as keyof typeof maxUsersLimits] });
                }}
              >
                <Select.Option value="basic">
                  <div>
                    <strong>Basic Plan</strong>
                    <div style={{ fontSize: '12px', color: '#666' }}>Perfect for small teams</div>
                  </div>
                </Select.Option>
                <Select.Option value="pro">
                  <div>
                    <strong>Pro Plan</strong>
                    <div style={{ fontSize: '12px', color: '#666' }}>Advanced features for growing teams</div>
                  </div>
                </Select.Option>
                <Select.Option value="enterprise">
                  <div>
                    <strong>Enterprise Plan</strong>
                    <div style={{ fontSize: '12px', color: '#666' }}>Full features for large organizations</div>
                  </div>
                </Select.Option>
              </Select>
            </Form.Item>

            <Form.Item
              label="Maximum Users"
              name="maxUsers"
              rules={[{ required: true, message: 'Please set maximum users' }]}
            >
              <Select placeholder="Select max users" size="large">
                <Select.Option value={10}>10 users</Select.Option>
                <Select.Option value={25}>25 users</Select.Option>
                <Select.Option value={50}>50 users</Select.Option>
                <Select.Option value={100}>100 users</Select.Option>
                <Select.Option value={500}>500 users</Select.Option>
                <Select.Option value={1000}>1000 users</Select.Option>
              </Select>
            </Form.Item>

            <Form.Item
              label="Initial Status"
              name="status"
              rules={[{ required: true, message: 'Please select initial status' }]}
            >
              <Select placeholder="Select initial status" size="large">
                <Select.Option value="active">Active (Ready to use)</Select.Option>
                <Select.Option value="inactive">Inactive (Setup required)</Select.Option>
              </Select>
            </Form.Item>
          </div>

          {/* Additional Options */}
          <div style={{ marginBottom: '32px' }}>
            <Title level={4} style={{ marginBottom: '16px', color: '#1f1f1f' }}>
              Additional Options
            </Title>
            
            <Form.Item
              name="sendWelcomeEmail"
              valuePropName="checked"
            >
              <Space>
                <Switch />
                <Text>Send welcome email with setup instructions to admin</Text>
              </Space>
            </Form.Item>
          </div>

          <Alert
            message="Security Notice"
            description="The tenant admin will receive an email to set up their password after creation. The tenant environment will be isolated and secure."
            type="success"
            showIcon
            style={{ marginBottom: '24px' }}
          />

          <Form.Item style={{ marginTop: '32px' }}>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                size="large"
              >
                Create Tenant
              </Button>
              <Button
                onClick={() => navigate('/tenant-management-new/list')}
                size="large"
              >
                Cancel
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default CreateTenantPage;
