import React from 'react';
import { Result, Button, Typography } from 'antd';
import { ClockCircleOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

const { Paragraph, Text } = Typography;

const AccessPendingPage: React.FC = () => {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      padding: '24px' 
    }}>
      <Result
        icon={<ClockCircleOutlined style={{ color: '#faad14' }} />}
        title="Access Request Pending"
        subTitle="Your account access is currently awaiting approval from an administrator"
        extra={[
          <Button key="logout" onClick={handleLogout} type="primary">
            Logout
          </Button>
        ]}
      >
        <div className="desc">
          <Paragraph>
            <Text strong style={{ fontSize: 16 }}>
              What happens now?
            </Text>
          </Paragraph>
          <Paragraph>
            1. An administrator will review your access request
          </Paragraph>
          <Paragraph>
            2. Once approved, you'll be able to log in with your credentials
          </Paragraph>
          <Paragraph>
            3. You'll receive an email notification when your request has been processed
          </Paragraph>
          <Paragraph>
            Please check back later or contact your system administrator if you have any questions.
          </Paragraph>
        </div>
      </Result>
    </div>
  );
};

export default AccessPendingPage;
