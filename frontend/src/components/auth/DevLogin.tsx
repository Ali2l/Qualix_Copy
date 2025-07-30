import React, { useState } from 'react';
import { Card, Form, Input, Button, Select, message, Space } from 'antd';
import { UserOutlined, MailOutlined } from '@ant-design/icons';
import { signInWithCustomToken } from 'firebase/auth';
import { auth } from '../../firebase';

const { Option } = Select;

interface DevLoginProps {
  onLogin?: () => void;
}

const DevLogin: React.FC<DevLoginProps> = ({ onLogin }) => {
  const [loading, setLoading] = useState(false);

  const handleDevLogin = async (values: any) => {
    setLoading(true);
    try {
      // Create a mock custom token for development
      // In a real app, this would come from your backend
      const mockToken = btoa(JSON.stringify({
        uid: values.uid,
        email: values.email,
        role: values.role,
        tenant_id: 'tenant-001',
        iat: Math.floor(Date.now() / 1000),
        exp: Math.floor(Date.now() / 1000) + 3600
      }));

      // For development, we'll simulate a successful login
      // In production, you would use signInWithCustomToken with a real token from your backend
      message.success(`Logged in as ${values.email} (${values.role})`);
      
      if (onLogin) {
        onLogin();
      }
    } catch (error) {
      console.error('Login error:', error);
      message.error('Login failed');
    } finally {
      setLoading(false);
    }
  };

  const quickLogin = (role: string) => {
    const userData = {
      uid: `dev-${role}-001`,
      email: `${role}@qualix.dev`,
      role: role
    };
    handleDevLogin(userData);
  };

  return (
    <div style={{ 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      minHeight: '100vh',
      background: '#f0f2f5'
    }}>
      <Card 
        title="Qualix - Development Login" 
        style={{ width: 400 }}
        extra={<span style={{ color: '#1890ff' }}>Dev Mode</span>}
      >
        <Form
          name="dev-login"
          onFinish={handleDevLogin}
          layout="vertical"
          initialValues={{
            uid: 'dev-user-001',
            email: 'dev@qualix.com',
            role: 'project_manager'
          }}
        >
          <Form.Item
            label="User ID"
            name="uid"
            rules={[{ required: true, message: 'Please input user ID!' }]}
          >
            <Input prefix={<UserOutlined />} placeholder="dev-user-001" />
          </Form.Item>

          <Form.Item
            label="Email"
            name="email"
            rules={[
              { required: true, message: 'Please input email!' },
              { type: 'email', message: 'Please enter a valid email!' }
            ]}
          >
            <Input prefix={<MailOutlined />} placeholder="dev@qualix.com" />
          </Form.Item>

          <Form.Item
            label="Role"
            name="role"
            rules={[{ required: true, message: 'Please select a role!' }]}
          >
            <Select placeholder="Select a role">
              <Option value="viewer">Viewer</Option>
              <Option value="qa_engineer">QA Engineer</Option>
              <Option value="project_manager">Project Manager</Option>
              <Option value="tenant_admin">Tenant Admin</Option>
              <Option value="super_admin">Super Admin</Option>
            </Select>
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              Login
            </Button>
          </Form.Item>
        </Form>

        <div style={{ marginTop: 16 }}>
          <p style={{ marginBottom: 8, color: '#666' }}>Quick Login:</p>
          <Space wrap>
            <Button size="small" onClick={() => quickLogin('qa_engineer')}>
              QA Engineer
            </Button>
            <Button size="small" onClick={() => quickLogin('project_manager')}>
              Project Manager
            </Button>
            <Button size="small" onClick={() => quickLogin('tenant_admin')}>
              Tenant Admin
            </Button>
          </Space>
        </div>

        <div style={{ marginTop: 16, padding: 8, background: '#f6ffed', border: '1px solid #b7eb8f', borderRadius: 4 }}>
          <small style={{ color: '#52c41a' }}>
            <strong>Development Mode:</strong> This is a simplified login for testing. 
            In production, proper Firebase authentication would be used.
          </small>
        </div>
      </Card>
    </div>
  );
};

export default DevLogin;