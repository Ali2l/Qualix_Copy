import React, { useState } from 'react';
import { Card, Form, Input, Button, Typography, Alert, message } from 'antd';
import { auth } from '../../firebase';
import { EmailAuthProvider, reauthenticateWithCredential, updatePassword } from 'firebase/auth';
import { axiosInstance } from '../../services/axiosConfig';
import { useNavigate } from 'react-router-dom';

const { Title, Paragraph } = Typography;

const ChangePasswordPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [completed, setCompleted] = useState(false);
  const navigate = useNavigate();

  const onFinish = async (values: any) => {
    const { currentPassword, newPassword } = values;
    const user = auth.currentUser;
    if (!user || !user.email) {
      message.error('No authenticated user.');
      return;
    }

    setLoading(true);
    try {
      // Reauthenticate
      const credential = EmailAuthProvider.credential(user.email, currentPassword);
      await reauthenticateWithCredential(user, credential);

      // Update password
      await updatePassword(user, newPassword);

      // Force token refresh
      await user.getIdToken(true);

      // Notify backend to clear require_password_change
      await axiosInstance.post('/api/v1/auth/password-change/complete');

      // Force token refresh again to pick up cleared claim
      await user.getIdToken(true);

      setCompleted(true);
      message.success('Password changed successfully');

      // Sign out and redirect to login so user re-authenticates with the new password
      await auth.signOut();
      navigate('/login', { replace: true });
    } catch (err: any) {
      console.error(err);
      const detail = err?.response?.data?.detail || err?.message || 'Failed to change password';
      message.error(detail);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-content">
      <Title level={3}>Change Password</Title>
      <Paragraph>
        For security, you must set a new password before accessing the application.
      </Paragraph>
      <Card>
        {completed && (
          <Alert type="success" showIcon message="Password updated" description="You can now navigate to the dashboard." style={{ marginBottom: 16 }} />
        )}
        <Form layout="vertical" onFinish={onFinish}>
          <Form.Item label="Current Password" name="currentPassword" rules={[{ required: true }]}> 
            <Input.Password placeholder="Current password" autoComplete="current-password" />
          </Form.Item>
          <Form.Item label="New Password" name="newPassword" rules={[{ required: true, min: 8, message: 'At least 8 characters' }]}> 
            <Input.Password placeholder="New password" autoComplete="new-password" />
          </Form.Item>
          <Form.Item label="Confirm Password" name="confirmPassword" dependencies={["newPassword"]} hasFeedback rules={[
            { required: true },
            ({ getFieldValue }) => ({
              validator(_, value) {
                if (!value || getFieldValue('newPassword') === value) return Promise.resolve();
                return Promise.reject(new Error('Passwords do not match'));
              },
            }),
          ]}>
            <Input.Password placeholder="Confirm new password" autoComplete="new-password" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading}>Change Password</Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default ChangePasswordPage;
