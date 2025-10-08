import React, { useState } from 'react';
import { Form, Input, Button, Card, Alert, Typography, Select, Space, Switch } from 'antd';
import { UserOutlined, LockOutlined, MailOutlined, CheckCircleOutlined, BulbOutlined } from '@ant-design/icons';
import { createUserWithEmailAndPassword, updateProfile } from 'firebase/auth';
import { auth } from '../../firebase';
import { Link } from 'react-router-dom';
import { useTheme } from '../../contexts/ThemeContext';

const { Title, Text } = Typography;
const { Option } = Select;

interface RegisterFormData {
  displayName: string;
  email: string;
  password: string;
  confirmPassword: string;
  requestedRole: string;
}

const RegisterForm: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [signupSuccess, setSignupSuccess] = useState(false);
  const [userEmail, setUserEmail] = useState('');
  const { toggleTheme, isDarkMode } = useTheme();

  const onFinish = async (values: RegisterFormData) => {
    if (values.password !== values.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // 1. Create user with Firebase Auth
      const userCredential = await createUserWithEmailAndPassword(
        auth, 
        values.email, 
        values.password
      );
      
      const user = userCredential.user;
      
      // Update the user's display name in Firebase Auth
      await updateProfile(user, {
        displayName: values.displayName
      });
      
      // 2. Create user access request in MongoDB through the API
      try {
        console.log('Submitting access request to backend:', {
          uid: user.uid,
          email: values.email,
          name: values.displayName,
          requested_role: values.requestedRole
        });
        
        // Build backend URL preserving current subdomain for tenant context
        const currentHost = window.location.hostname; // e.g. site.127.0.0.1.nip.io
        const protocol = window.location.protocol;
        const API_BASE_URL = `${protocol}//${currentHost}:8000`;

        console.log('Submitting access request to:', `${API_BASE_URL}/api/v1/requests/access`);
        
        const response = await fetch(`${API_BASE_URL}/api/v1/requests/access`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            uid: user.uid,
            email: values.email,
            name: values.displayName,
            requested_role: values.requestedRole
          })
          // Include credentials if needed for CORS
          // credentials: 'include',
        });
        
        if (!response.ok) {
          throw new Error(`Failed to create access request: ${response.status}`);
        }
        
        console.log('Access request submitted successfully');
      } catch (apiError: any) {
        console.error('Failed to submit access request:', apiError);
        // Show error message but continue with the signup process
        setError('Your account was created but there was an issue with your access request: ' + 
          (apiError.message || 'Unknown error'));
      }
      
      // 3. Sign out the user immediately (they can't login until approved)
      await auth.signOut();
      
      // 4. Show success message
      setUserEmail(values.email);
      setSignupSuccess(true);
      form.resetFields();
      
    } catch (error: any) {
      console.error('Signup error:', error);
      
      // Handle specific Firebase Auth errors
      let errorMessage = 'Registration failed. Please try again.';
      
      if (error.code === 'auth/email-already-in-use') {
        errorMessage = 'An account with this email already exists.';
      } else if (error.code === 'auth/weak-password') {
        errorMessage = 'Password should be at least 6 characters.';
      } else if (error.code === 'auth/invalid-email') {
        errorMessage = 'Please enter a valid email address.';
      }
      
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  if (signupSuccess) {
    return (
      <div className={`login-container ${isDarkMode ? 'dark-theme' : ''}`} style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        minHeight: '100vh',
        background: isDarkMode ? 'var(--bg-color-dark)' : '#f0f2f5'
      }}>
        <Card style={{ maxWidth: 500, width: '100%' }}>
          <div style={{ textAlign: 'center', marginBottom: 24 }}>
            <CheckCircleOutlined 
              style={{ 
                fontSize: 64, 
                color: '#52c41a', 
                marginBottom: 16 
              }} 
            />
            <Title level={2}>Registration Successful!</Title>
          </div>
          
          <Alert
            message="Account Created Successfully"
            description={
              <div>
                <p>Your account has been created with email: <strong>{userEmail}</strong></p>
                <p>Your request for access is now pending administrator approval.</p>
                <p>You will receive a notification when your account is approved.</p>
              </div>
            }
            type="success"
            showIcon
            style={{ marginBottom: 24 }}
          />
          
          <div style={{ textAlign: 'center' }}>
            <Space direction="vertical">
              <Text type="secondary">
                You cannot login until your account is approved by an administrator.
              </Text>
              <Link to="/login">
                <Button type="primary" size="large">
                  Back to Login
                </Button>
              </Link>
            </Space>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div className={`login-container ${isDarkMode ? 'dark-theme' : ''}`} style={{ 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      minHeight: '100vh',
      background: isDarkMode ? 'var(--bg-color-dark)' : '#f0f2f5'
    }}>
      <Card className="login-card" style={{ width: 400, boxShadow: '0 4px 8px rgba(0,0,0,0.1)' }}>
        <div style={{ textAlign: 'center', marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <Title level={2}>Qualix</Title>
            <p style={{ color: isDarkMode ? 'rgba(255, 255, 255, 0.65)' : '#666' }}>Create your account</p>
          </div>
          <div>
            <Switch
              checkedChildren={<BulbOutlined />}
              unCheckedChildren={<BulbOutlined />}
              checked={isDarkMode}
              onChange={toggleTheme}
              style={{ marginLeft: 16 }}
            />
          </div>
        </div>

        {error && (
          <Alert
            message={error}
            type="error"
            showIcon
            style={{ marginBottom: 16 }}
          />
        )}

        <Form
          form={form}
          name="register"
          onFinish={onFinish}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="displayName"
            rules={[
              { required: true, message: 'Please enter your full name' },
              { min: 2, message: 'Name must be at least 2 characters' }
            ]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="Full Name"
              autoComplete="name"
            />
          </Form.Item>
          <Form.Item
            name="email"
            rules={[
              { required: true, message: 'Please input your email!' },
              { type: 'email', message: 'Please enter a valid email!' }
            ]}
          >
            <Input
              prefix={<MailOutlined />}
              placeholder="Email"
              autoComplete="email"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[
              { required: true, message: 'Please input your password!' },
              { min: 6, message: 'Password must be at least 6 characters!' }
            ]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="Password"
              autoComplete="new-password"
            />
          </Form.Item>

          <Form.Item
            name="confirmPassword"
            rules={[
              { required: true, message: 'Please confirm your password!' },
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
              prefix={<LockOutlined />}
              placeholder="Confirm Password"
              autoComplete="new-password"
            />
          </Form.Item>

          <Form.Item
            name="requestedRole"
            rules={[{ required: true, message: 'Please select your role' }]}
          >
            <Select placeholder="Select your role">
              <Option value="viewer">Viewer</Option>
              <Option value="qa_engineer">QA Engineer</Option>
              <Option value="project_manager">Project Manager</Option>
              <Option value="tenant_admin">Tenant Admin</Option>
            </Select>
          </Form.Item>
          
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              style={{ width: '100%' }}
            >
              Create Account
            </Button>
          </Form.Item>

          <div style={{ textAlign: 'center' }}>
            <span style={{ color: isDarkMode ? 'rgba(255, 255, 255, 0.65)' : '#666' }}>Already have an account? </span>
            <Link to="/login">Sign in</Link>
          </div>
        </Form>
        
        <Alert
          message="Account Approval Required"
          description="New accounts require administrator approval before you can login. You will be notified once your account is approved."
          type="info"
          showIcon
          style={{ marginTop: 24 }}
        />
      </Card>
    </div>
  );
};

export default RegisterForm;