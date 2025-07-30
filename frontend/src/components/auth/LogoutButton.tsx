import React, { useState } from 'react';
import { Button, Modal } from 'antd';
import { LogoutOutlined } from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

interface LogoutButtonProps {
  type?: 'primary' | 'default' | 'dashed' | 'link' | 'text';
  size?: 'small' | 'middle' | 'large';
  showConfirm?: boolean;
  children?: React.ReactNode;
}

const LogoutButton: React.FC<LogoutButtonProps> = ({
  type = 'default',
  size = 'middle',
  showConfirm = true,
  children
}) => {
  const [loading, setLoading] = useState(false);
  const { logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    setLoading(true);
    try {
      await logout();
      navigate('/login');
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      setLoading(false);
    }
  };

  const showLogoutConfirm = () => {
    Modal.confirm({
      title: 'Sign Out',
      content: 'Are you sure you want to sign out?',
      okText: 'Sign Out',
      cancelText: 'Cancel',
      onOk: handleLogout,
    });
  };

  const onClick = showConfirm ? showLogoutConfirm : handleLogout;

  return (
    <Button
      type={type}
      size={size}
      icon={<LogoutOutlined />}
      loading={loading}
      onClick={onClick}
    >
      {children || 'Sign Out'}
    </Button>
  );
};

export default LogoutButton;