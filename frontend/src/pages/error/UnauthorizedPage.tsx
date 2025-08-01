import React from 'react';
import { Result, Button } from 'antd';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const UnauthorizedPage: React.FC = () => {
  const navigate = useNavigate();
  const { currentUser, role } = useAuth();

  const handleGoBack = () => {
    window.history.back();
  };

  const handleGoToDashboard = () => {
    navigate('/dashboard');
  };

  const handleGoToLogin = () => {
    navigate('/login');
  };

  return (
    <Result
      status="403"
      title="403 - Access Denied"
      subTitle={
        currentUser 
          ? `Sorry, your current role (${role || 'unknown'}) doesn't have permission to access this resource.`
          : "You need to be logged in to access this resource."
      }
      extra={[
        currentUser ? (
          <Button key="back" onClick={handleGoBack}>
            Go Back
          </Button>
        ) : (
          <Button key="login" type="primary" onClick={handleGoToLogin}>
            Login
          </Button>
        ),
        currentUser && (
          <Button key="dashboard" type="primary" onClick={handleGoToDashboard}>
            Go to Dashboard
          </Button>
        )
      ].filter(Boolean)}
    />
  );
};

export default UnauthorizedPage;