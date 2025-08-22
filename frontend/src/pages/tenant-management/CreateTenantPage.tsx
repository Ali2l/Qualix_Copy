import React, { useState } from 'react';
import { Form, Input, Select, Button, Card, Space, Typography, Alert, Switch, InputNumber } from 'antd';
import { ArrowLeftOutlined, PlusOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';

const { Title } = Typography;
const { Option } = Select;
const { TextArea } = Input;

interface CreateTenantForm {
  // Tenant Information
  tenantName: string;
  subdomain: string;
  description?: string;
  
  // Admin User Information
  adminName: string;
  adminEmail: string;
  
  // Plan Selection
  plan: 'basic' | 'pro' | 'enterprise';
  maxUsers: number;
  
  // Options
  sendWelcomeEmail: boolean;
  enableAnalytics: boolean;
  customDomain?: string;
  
  // Resource Allocation
  maxStorageGB: number;
  maxAPICallsPerMonth: number;
}

const CreateTenantPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (values: CreateTenantForm) => {
    setLoading(true);
    try {
      // TODO: Replace with actual API call to /api/admin/tenants
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      console.log('Creating tenant with values:', values);
      
      // Show success message and navigate back
      navigate('/tenant-management-new/list');
    } catch (error) {
      console.error('Error creating tenant:', error);
    } finally {
      setLoading(false);
    }
  };

  const planOptions = [
    {
      value: 'basic',
      label: 'Basic Plan',
      description: 'Up to 25 users, 10GB storage',
      maxUsers: 25,
      maxStorage: 10,
      maxAPICalls: 10000
    },
    {
      value: 'pro',
      label: 'Pro Plan',
      description: 'Up to 100 users, 50GB storage',
      maxUsers: 100,
      maxStorage: 50,
      maxAPICalls: 50000
    },
    {
      value: 'enterprise',
      label: 'Enterprise Plan',
      description: 'Unlimited users, 500GB storage',
      maxUsers: -1,
      maxStorage: 500,
      maxAPICalls: 200000
    }
  ];

  const handlePlanChange = (planValue: string) => {
    const selectedPlan = planOptions.find(p => p.value === planValue);
    if (selectedPlan) {
      form.setFieldsValue({
        maxUsers: selectedPlan.maxUsers === -1 ? 1000 : selectedPlan.maxUsers,
        maxStorageGB: selectedPlan.maxStorage,
        maxAPICallsPerMonth: selectedPlan.maxAPICalls
      });
    }
  };

  return (
    <div style={{ padding: '24px' }}>
      <div style={{ marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <Button 
          icon={<ArrowLeftOutlined />} 
          onClick={() => navigate('/tenant-management-new/list')}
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
        description="Creating a new tenant will set up a separate organization space with its own users, data, and settings. The admin user will have full access to manage the tenant."
        type="info"
        showIcon
        style={{ marginBottom: '24px' }}
      />

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        initialValues={{
          plan: 'pro',
          maxUsers: 100,
          maxStorageGB: 50,
          maxAPICallsPerMonth: 50000,
          sendWelcomeEmail: true,
          enableAnalytics: true
        }}
      >
        <Card title="Tenant Information" style={{ marginBottom: '16px' }}>
          <Form.Item
            name="tenantName"
            label="Organization Name"
            rules={[{ required: true, message: 'Please enter the organization name' }]}
          >
            <Input placeholder="e.g. Acme Corporation" />
          </Form.Item>

          <Form.Item
            name="subdomain"
            label="Subdomain"
            rules={[
              { required: true, message: 'Please enter a subdomain' },
              { pattern: /^[a-z0-9-]+$/, message: 'Subdomain can only contain lowercase letters, numbers, and hyphens' }
            ]}
          >
            <Input 
              placeholder="acme" 
              addonAfter=".qualix.com"
            />
          </Form.Item>

          <Form.Item
            name="description"
            label="Description (Optional)"
          >
            <TextArea 
              placeholder="Brief description of the organization"
              rows={3}
            />
          </Form.Item>

          <Form.Item
            name="customDomain"
            label="Custom Domain (Optional)"
          >
            <Input placeholder="e.g. app.acme.com" />
          </Form.Item>
        </Card>

        <Card title="Admin User Information" style={{ marginBottom: '16px' }}>
          <Form.Item
            name="adminName"
            label="Admin Name"
            rules={[{ required: true, message: 'Please enter the admin name' }]}
          >
            <Input placeholder="John Doe" />
          </Form.Item>

          <Form.Item
            name="adminEmail"
            label="Admin Email"
            rules={[
              { required: true, message: 'Please enter the admin email' },
              { type: 'email', message: 'Please enter a valid email address' }
            ]}
          >
            <Input placeholder="admin@acme.com" />
          </Form.Item>
        </Card>

        <Card title="Plan Selection" style={{ marginBottom: '16px' }}>
          <Form.Item
            name="plan"
            label="Subscription Plan"
            rules={[{ required: true, message: 'Please select a plan' }]}
          >
            <Select onChange={handlePlanChange}>
              {planOptions.map(option => (
                <Option key={option.value} value={option.value}>
                  <div>
                    <div style={{ fontWeight: 500 }}>{option.label}</div>
                    <div style={{ fontSize: '12px', color: '#666' }}>{option.description}</div>
                  </div>
                </Option>
              ))}
            </Select>
          </Form.Item>

          <div style={{ display: 'flex', gap: '16px' }}>
            <Form.Item
              name="maxUsers"
              label="Max Users"
              style={{ flex: 1 }}
            >
              <InputNumber
                min={1}
                max={10000}
                style={{ width: '100%' }}
              />
            </Form.Item>

            <Form.Item
              name="maxStorageGB"
              label="Storage Limit (GB)"
              style={{ flex: 1 }}
            >
              <InputNumber
                min={1}
                max={1000}
                style={{ width: '100%' }}
              />
            </Form.Item>

            <Form.Item
              name="maxAPICallsPerMonth"
              label="API Calls/Month"
              style={{ flex: 1 }}
            >
              <InputNumber
                min={1000}
                max={1000000}
                step={1000}
                style={{ width: '100%' }}
              />
            </Form.Item>
          </div>
        </Card>

        <Card title="Options" style={{ marginBottom: '24px' }}>
          <Form.Item
            name="sendWelcomeEmail"
            label="Send Welcome Email"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item
            name="enableAnalytics"
            label="Enable Analytics"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>
        </Card>

        <Space>
          <Button 
            type="primary" 
            htmlType="submit" 
            loading={loading}
            icon={<PlusOutlined />}
          >
            Create Tenant
          </Button>
          <Button onClick={() => navigate('/tenant-management-new/list')}>
            Cancel
          </Button>
        </Space>
      </Form>
    </div>
  );
};

export default CreateTenantPage;
