import React, { useState } from 'react';
import { Card, Descriptions, Typography, Form, Input, Button, Alert, message } from 'antd';
import { useAuth } from '../../contexts/AuthContext';
import { auth } from '../../firebase';
import { EmailAuthProvider, reauthenticateWithCredential, updatePassword } from 'firebase/auth';
import { axiosInstance } from '../../services/axiosConfig';

const { Title, Paragraph } = Typography;

const ProfilePage: React.FC = () => {
  const { currentUser } = useAuth();
  const [msgApi, contextHolder] = message.useMessage();
  const [loading, setLoading] = useState(false);
  const [completed, setCompleted] = useState(false);

  const onFinish = async (values: any) => {
    const { currentPassword, newPassword } = values;
    const user = auth.currentUser;
    if (!user || !user.email) {
      msgApi.error('No authenticated user.');
      return;
    }

    setLoading(true);
    try {
      const credential = EmailAuthProvider.credential(user.email, currentPassword);
      await reauthenticateWithCredential(user, credential);
      await updatePassword(user, newPassword);
      await user.getIdToken(true);
      try {
        await axiosInstance.post('/api/v1/auth/password-change/complete');
        await user.getIdToken(true);
      } catch (notifyErr) {
        // Non-blocking: password changed succeeded; backend claim clear can be retried later
        console.warn('Password changed, but claim clearing notify failed:', notifyErr);
      }

      setCompleted(true);
      msgApi.success('Password changed successfully');
      // You remain signed in after password change per current settings.
    } catch (err: any) {
      console.error(err);
      const detail = err?.response?.data?.detail || err?.message || 'Failed to change password';
      msgApi.error(detail);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-content">
      {contextHolder}
      <Title level={3}>Profile</Title>
      <Card style={{ marginBottom: 16 }}>
        <Descriptions column={1} bordered size="small">
          <Descriptions.Item label="Name">{currentUser?.displayName || '-'}</Descriptions.Item>
          <Descriptions.Item label="Email">{currentUser?.email || '-'}</Descriptions.Item>
          <Descriptions.Item label="Role">{currentUser?.role || '-'}</Descriptions.Item>
        </Descriptions>
      </Card>

      <Card>
        <Title level={4}>Change Password</Title>
        <Paragraph type="secondary">Update your password below. You will stay signed in.</Paragraph>
        {completed && (
          <Alert type="success" showIcon message="Password updated" style={{ marginBottom: 16 }} />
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
            <Button type="primary" htmlType="submit" loading={loading}>Update Password</Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default ProfilePage;
