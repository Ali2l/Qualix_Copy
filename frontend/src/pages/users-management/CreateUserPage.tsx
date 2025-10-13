import React, { useState, useEffect, useCallback } from 'react';
import { Form, Input, Select, Button, Card, message, Space, Typography, Alert } from 'antd';
import { UserOutlined, MailOutlined, TeamOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { apiClient } from '../../services/api';

const { Title } = Typography;

interface CreateUserForm {
  name: string;
  email: string;
  password: string;
  confirmPassword: string;
  role: string;
  status: 'pending' | 'approved';
  tenantId?: string;
}

interface Tenant {
  id: string;
  name: string;
  subdomain: string;
  status: 'active' | 'inactive';
}

const CreateUserPage: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [tenantsLoading, setTenantsLoading] = useState(false);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const { currentUser } = useAuth();
  const navigate = useNavigate();
  const isSuperAdmin = currentUser?.role === 'super_admin';

  // Load available tenants for super admin
  const loadTenants = useCallback(async () => {
    if (!isSuperAdmin) return;
    
    setTenantsLoading(true);
    try {
      // TODO: Replace with actual API call to /api/admin/tenants
      await new Promise(resolve => setTimeout(resolve, 500));
      
      const mockTenants: Tenant[] = [
        { id: 'tenant-1', name: 'Acme Corporation', subdomain: 'acme', status: 'active' },
        { id: 'tenant-2', name: 'Beta Industries', subdomain: 'beta', status: 'active' },
        { id: 'tenant-3', name: 'Gamma LLC', subdomain: 'gamma', status: 'active' },
      ];
      
      setTenants(mockTenants);
    } catch (error) {
      message.error('Failed to load tenants');
    } finally {
      setTenantsLoading(false);
    }
  }, [isSuperAdmin]);

  useEffect(() => {
    loadTenants();
  }, [loadTenants]);

  const handleSubmit = async (values: CreateUserForm) => {
    // Validate password match
    if (values.password !== values.confirmPassword) {
      message.error('Passwords do not match');
      return;
    }

    setLoading(true);
    try {
      const payload = {
        name: values.name,
        email: values.email,
        password: values.password,
        role: values.role,
        status: values.status
      };
      
      console.log('Creating user:', payload);
      const response = await apiClient.post('/api/v1/users/', payload);
      
      message.success(`User ${values.name} created successfully!`);
      
      // Navigate to users list
      navigate('/users-management/users');
    } catch (error: any) {
      console.error('Failed to create user:', error);
      
      let errorMessage = 'Failed to create user';
      if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '24px', maxWidth: '800px', margin: '0 auto' }}>
      <Card>
        <div style={{ marginBottom: '24px' }}>
          <Title level={2} style={{ margin: 0 }}>Create New User</Title>
          <p style={{ margin: '8px 0 0 0', color: '#666' }}>
            Add a new user with appropriate role and permissions
          </p>
        </div>

        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          autoComplete="off"
          requiredMark={false}
          initialValues={{
            status: 'pending',
            role: 'viewer'
          }}
        >
          {isSuperAdmin && (
            <Alert
              message="Super Admin Mode"
              description="You can create users for any user and assign elevated roles."
              type="info"
              showIcon
              style={{ marginBottom: '24px' }}
            />
          )}
          <Form.Item
            label="Full Name"
            name="name"
            rules={[
              { required: true, message: 'Please enter the user\'s full name' },
              { min: 2, message: 'Name must be at least 2 characters' }
            ]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="Enter full name"
              size="large"
            />
          </Form.Item>

          <Form.Item
            label="Email Address"
            name="email"
            rules={[
              { required: true, message: 'Please enter the email address' },
              { type: 'email', message: 'Please enter a valid email address' }
            ]}
          >
            <Input
              prefix={<MailOutlined />}
              placeholder="Enter email address"
              size="large"
              autoComplete="email"
            />
          </Form.Item>

          <Form.Item
            label="Password"
            name="password"
            rules={[
              { required: true, message: 'Please enter a password' },
              { min: 6, message: 'Password must be at least 6 characters' }
            ]}
          >
            <Input.Password
              placeholder="Enter password"
              size="large"
              autoComplete="new-password"
            />
          </Form.Item>

          <Form.Item
            label="Confirm Password"
            name="confirmPassword"
            rules={[
              { required: true, message: 'Please confirm the password' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) {
                    return Promise.resolve();
                  }
                  return Promise.reject(new Error('Passwords do not match!'));
                },
              }),
            ]}
          >
            <Input.Password
              placeholder="Confirm password"
              size="large"
              autoComplete="new-password"
            />
          </Form.Item>

          {isSuperAdmin && (
            <Form.Item
              label="Tenant"
              name="tenantId"
              rules={[{ required: true, message: 'Please select a tenant' }]}
            >
              <Select 
                placeholder="Select tenant" 
                size="large"
                loading={tenantsLoading}
                showSearch
                optionFilterProp="children"
              >
                {tenants.map(tenant => (
                  <Select.Option key={tenant.id} value={tenant.id}>
                    <Space>
                      <TeamOutlined />
                      {tenant.name} ({tenant.subdomain})
                    </Space>
                  </Select.Option>
                ))}
              </Select>
            </Form.Item>
          )}

          <Form.Item
            label="Role"
            name="role"
            rules={[{ required: true, message: 'Please select a role' }]}
          >
            <Select placeholder="Select user role" size="large">
              <Select.Option value="viewer">Viewer</Select.Option>
              <Select.Option value="qa_engineer">QA Engineer</Select.Option>
              <Select.Option value="project_manager">Project Manager</Select.Option>
              <Select.Option value="tenant_admin">Tenant Admin</Select.Option>
              {isSuperAdmin && (
                <Select.Option value="super_admin">Super Admin</Select.Option>
              )}
            </Select>
          </Form.Item>

          <Form.Item
            label="Initial Status"
            name="status"
            rules={[{ required: true, message: 'Please select initial status' }]}
            help="Users with 'pending' status will need approval before accessing the system"
          >
            <Select placeholder="Select initial status" size="large">
              <Select.Option value="pending">Pending Approval</Select.Option>
              <Select.Option value="approved">Approved (Active)</Select.Option>
            </Select>
          </Form.Item>


          <Form.Item style={{ marginTop: '32px' }}>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                size="large"
                disabled={isSuperAdmin && tenantsLoading}
              >
                Create User
              </Button>
              <Button
                onClick={() => navigate('/users-management/users')}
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

export default CreateUserPage;
