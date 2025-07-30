import React from 'react';
import { Layout, Button, Space, Dropdown, Avatar, Typography } from 'antd';
import { 
  MenuUnfoldOutlined, 
  MenuFoldOutlined,
  UserOutlined,
  SettingOutlined
} from '@ant-design/icons';
import { useAuth } from '../../contexts/AuthContext';
import LogoutButton from '../auth/LogoutButton';

const { Header: AntHeader } = Layout;
const { Text } = Typography;

interface HeaderProps {
  collapsed: boolean;
  onToggle: () => void;
}

const Header: React.FC<HeaderProps> = ({ collapsed, onToggle }) => {
  const { currentUser } = useAuth();

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: 'Profile',
      onClick: () => {
        // TODO: Navigate to profile page
        console.log('Navigate to profile');
      }
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: 'Settings',
      onClick: () => {
        // TODO: Navigate to settings page
        console.log('Navigate to settings');
      }
    },
    {
      type: 'divider' as const
    },
    {
      key: 'logout',
      label: <LogoutButton type="text" showConfirm={false}>Sign Out</LogoutButton>
    }
  ];

  return (
    <AntHeader style={{
      padding: '0 16px',
      background: '#fff',
      borderBottom: '1px solid #f0f0f0',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      position: 'sticky',
      top: 0,
      zIndex: 1,
      marginLeft: collapsed ? 80 : 200,
      transition: 'margin-left 0.2s'
    }}>
      <Button
        type="text"
        icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
        onClick={onToggle}
        style={{
          fontSize: '16px',
          width: 64,
          height: 64,
        }}
      />

      <Space>
        {currentUser && (
          <Dropdown
            menu={{ items: userMenuItems }}
            placement="bottomRight"
            arrow
          >
            <Space style={{ cursor: 'pointer', padding: '8px 12px' }}>
              <Avatar 
                size="small" 
                icon={<UserOutlined />}
                src={currentUser.photoURL}
              />
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start' }}>
                <Text strong style={{ fontSize: '14px' }}>
                  {currentUser.displayName || 'User'}
                </Text>
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  {currentUser.role?.replace('_', ' ').toUpperCase()}
                </Text>
              </div>
            </Space>
          </Dropdown>
        )}
      </Space>
    </AntHeader>
  );
};

export default Header;