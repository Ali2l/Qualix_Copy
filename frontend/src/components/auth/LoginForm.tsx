import React, { useState } from 'react';
import { Form, Input, Button, Card, Alert, Typography, Switch, message } from 'antd';
import { UserOutlined, LockOutlined, BulbOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import { useNavigate, Link } from 'react-router-dom';
import { useTheme } from '../../contexts/ThemeContext';
import { sendPasswordResetEmail } from 'firebase/auth';
import { auth } from '../../firebase';

const { Title } = Typography;

interface LoginFormData {
  email: string;
  password: string;
}

const LoginForm: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resetLoading, setResetLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();
  const { toggleTheme, isDarkMode } = useTheme();

  const onFinish = async (values: LoginFormData) => {
    setLoading(true);
    setError(null);

    try {
      await login(values.email, values.password);
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleForgotPassword = async (email: string) => {
    if (!email) {
      message.error('Please enter your email address first');
      return;
    }

    setResetLoading(true);
    try {
      await sendPasswordResetEmail(auth, email);
      message.success('Password reset email sent! Check your inbox.');
    } catch (err: any) {
      console.error('Password reset error:', err);
      let errorMessage = 'Failed to send password reset email.';
      
      if (err.code === 'auth/user-not-found') {
        errorMessage = 'No account found with this email address.';
      } else if (err.code === 'auth/invalid-email') {
        errorMessage = 'Please enter a valid email address.';
      }
      
      message.error(errorMessage);
    } finally {
      setResetLoading(false);
    }
  };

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
            <p style={{ color: isDarkMode ? 'rgba(255, 255, 255, 0.65)' : '#666' }}>Sign in to your account</p>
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
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="email"
            rules={[
              { required: true, message: 'Please input your email!' },
              { type: 'email', message: 'Please enter a valid email!' }
            ]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="Email"
              autoComplete="email"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: 'Please input your password!' }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="Password"
              autoComplete="current-password"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              style={{ width: '100%' }}
            >
              Sign In
            </Button>
          </Form.Item>

          <div style={{ textAlign: 'center', marginBottom: 16 }}>
            <Button 
              type="link" 
              onClick={() => {
                const form = document.querySelector('form');
                const emailInput = form?.querySelector('input[type="email"]') as HTMLInputElement;
                const email = emailInput?.value || '';
                handleForgotPassword(email);
              }}
              loading={resetLoading}
              style={{ padding: 0 }}
            >
              Forgot your password?
            </Button>
          </div>

          <div style={{ textAlign: 'center' }}>
            <span style={{ color: '#666' }}>Don't have an account? </span>
            <Link to="/register">Create one</Link>
          </div>
        </Form>
      </Card>
    </div>
  );
};

export default LoginForm;