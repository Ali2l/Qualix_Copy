import React, { useState } from 'react';
import { Form, Input, Button, Card, Typography, message, Space, Alert } from 'antd';
import { UserOutlined, MailOutlined, LockOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { createUserWithEmailAndPassword, updateProfile } from 'firebase/auth';
import { auth } from '../../firebase';
import { Link } from 'react-router-dom';
import { userService } from '../../services/userService';

const { Title, Text } = Typography;

interface SignupFormData {
  displayName: string;
  email: string;
  password: string;
  confirmPassword: string;
}

const SignupForm: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [signupSuccess, setSignupSuccess] = useState(false);
  const [userEmail, setUserEmail] = useState('');

  const handleSignup = async (values: SignupFormData) => {
    setLoading(true);
    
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
      
      // 2. Create user profile in MongoDB through the API
      try {
        console.log('Attempting to create user profile in backend:', {
          uid: user.uid,
          email: values.email,
          displayName: values.displayName
        });
        
        const response = await userService.createUserProfile({
          uid: user.uid,
          email: values.email,
          displayName: values.displayName,
          role: 'pending', // Explicitly set role
          status: 'pending' // Explicitly set status
        });
        
        console.log('User profile created successfully:', response);
      } catch (apiError: any) {
        console.error('Failed to create user profile in MongoDB:', apiError);
        // Show error message but continue with the signup process
        message.warning('Your account was created but there was an issue saving your profile: ' + 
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
      let errorMessage = 'Signup failed. Please try again.';
      
      if (error.code === 'auth/email-already-in-use') {
        errorMessage = 'An account with this email already exists.';
      } else if (error.code === 'auth/weak-password') {
        errorMessage = 'Password should be at least 6 characters.';
      } else if (error.code === 'auth/invalid-email') {
        errorMessage = 'Please enter a valid email address.';
      }
      
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  if (signupSuccess) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        minHeight: '100vh',
        padding: '20px'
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
            <Title level={2}>Signup Successful!</Title>
          </div>
          
          <Alert
            message="Account Created Successfully"
            description={
              <div>
                <p>Your account has been created with email: <strong>{userEmail}</strong></p>
                <p>Your account is now awaiting admin approval. You will receive an email notification once your account has been approved.</p>
                <p>Please contact your administrator if you need immediate access.</p>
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
    <div style={{ 
      display: 'flex', 
      justifyContent: 'center', 
      alignItems: 'center', 
      minHeight: '100vh',
      padding: '20px'
    }}>
      <Card style={{ maxWidth: 400, width: '100%' }}>
        <div style={{ textAlign: 'center', marginBottom: 24 }}>
          <Title level={2}>Create Account</Title>
          <Text type="secondary">
            Sign up for Qualix - QA Test Management Platform
          </Text>
        </div>

        <Form
          form={form}
          name="signup"
          onFinish={handleSignup}
          layout="vertical"
          size="large"
        >
          <Form.Item
            name="displayName"
            label="Full Name"
            rules={[
              { required: true, message: 'Please enter your full name' },
              { min: 2, message: 'Name must be at least 2 characters' }
            ]}
          >
            <Input 
              prefix={<UserOutlined />} 
              placeholder="Enter your full name"
            />
          </Form.Item>

          <Form.Item
            name="email"
            label="Email Address"
            rules={[
              { required: true, message: 'Please enter your email' },
              { type: 'email', message: 'Please enter a valid email' }
            ]}
          >
            <Input 
              prefix={<MailOutlined />} 
              placeholder="Enter your email address"
            />
          </Form.Item>

          <Form.Item
            name="password"
            label="Password"
            rules={[
              { required: true, message: 'Please enter your password' },
              { min: 6, message: 'Password must be at least 6 characters' }
            ]}
          >
            <Input.Password 
              prefix={<LockOutlined />} 
              placeholder="Enter your password"
            />
          </Form.Item>

          <Form.Item
            name="confirmPassword"
            label="Confirm Password"
            dependencies={['password']}
            rules={[
              { required: true, message: 'Please confirm your password' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) {
                    return Promise.resolve();
                  }
                  return Promise.reject(new Error('Passwords do not match'));
                },
              }),
            ]}
          >
            <Input.Password 
              prefix={<LockOutlined />} 
              placeholder="Confirm your password"
            />
          </Form.Item>

          <Form.Item style={{ marginBottom: 16 }}>
            <Button 
              type="primary" 
              htmlType="submit" 
              loading={loading}
              block
            >
              Create Account
            </Button>
          </Form.Item>

          <div style={{ textAlign: 'center' }}>
            <Text type="secondary">
              Already have an account? <Link to="/login">Sign in</Link>
            </Text>
          </div>
        </Form>

        <Alert
          message="Account Approval Required"
          description="New accounts require administrator approval before you can login. You will be notified via email once your account is approved."
          type="info"
          showIcon
          style={{ marginTop: 24 }}
        />
      </Card>
    </div>
  );
};

export default SignupForm;