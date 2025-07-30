import React from 'react';
import { Layout, Menu } from 'antd';
import { 
  ProjectOutlined, 
  FileTextOutlined, 
  CheckSquareOutlined,
  SettingOutlined,
  DashboardOutlined
} from '@ant-design/icons';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth, UserRole } from '../../contexts/AuthContext';

const { Sider } = Layout;

interface SidebarProps {
  collapsed: boolean;
}

interface MenuItem {
  key: string;
  icon: React.ReactNode;
  label: string;
  path: string;
  roles?: UserRole[];
}

const menuItems: MenuItem[] = [
  {
    key: 'projects',
    icon: <ProjectOutlined />,
    label: 'Projects',
    path: '/projects'
  },
  {
    key: 'stories',
    icon: <FileTextOutlined />,
    label: 'User Stories',
    path: '/stories'
  },
  {
    key: 'testcases',
    icon: <CheckSquareOutlined />,
    label: 'Test Cases',
    path: '/testcases'
  },
  {
    key: 'admin',
    icon: <DashboardOutlined />,
    label: 'Admin',
    path: '/admin',
    roles: ['super_admin', 'tenant_admin']
  }
];

const Sidebar: React.FC<SidebarProps> = ({ collapsed }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { currentUser, hasAnyRole } = useAuth();

  // Filter menu items based on user role
  const filteredMenuItems = menuItems.filter(item => {
    if (!item.roles) return true;
    return hasAnyRole(item.roles);
  });

  // Get selected key based on current path
  const getSelectedKey = () => {
    const path = location.pathname;
    const item = menuItems.find(item => path.startsWith(item.path));
    return item ? [item.key] : [];
  };

  const handleMenuClick = ({ key }: { key: string }) => {
    const item = menuItems.find(item => item.key === key);
    if (item) {
      navigate(item.path);
    }
  };

  return (
    <Sider 
      trigger={null} 
      collapsible 
      collapsed={collapsed}
      style={{
        overflow: 'auto',
        height: '100vh',
        position: 'fixed',
        left: 0,
        top: 0,
        bottom: 0,
      }}
    >
      <div style={{
        height: 64,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'rgba(255, 255, 255, 0.2)',
        margin: '16px',
        borderRadius: '6px'
      }}>
        <h2 style={{ 
          color: 'white', 
          margin: 0,
          fontSize: collapsed ? '16px' : '20px',
          fontWeight: 'bold'
        }}>
          {collapsed ? 'Q' : 'Qualix'}
        </h2>
      </div>

      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={getSelectedKey()}
        onClick={handleMenuClick}
        items={filteredMenuItems.map(item => ({
          key: item.key,
          icon: item.icon,
          label: item.label
        }))}
      />

      {/* User info at bottom */}
      {!collapsed && currentUser && (
        <div style={{
          position: 'absolute',
          bottom: 16,
          left: 16,
          right: 16,
          padding: '12px',
          background: 'rgba(255, 255, 255, 0.1)',
          borderRadius: '6px',
          color: 'white',
          fontSize: '12px'
        }}>
          <div style={{ fontWeight: 'bold', marginBottom: 4 }}>
            {currentUser.displayName || currentUser.email}
          </div>
          <div style={{ opacity: 0.8 }}>
            {currentUser.role?.replace('_', ' ').toUpperCase()}
          </div>
        </div>
      )}
    </Sider>
  );
};

export default Sidebar;