import React from 'react';
import { Menu, Layout, theme } from 'antd';
import {
  DashboardOutlined,
  FileTextOutlined,
  ProjectOutlined,
  TeamOutlined,
  SettingOutlined,
  UserOutlined,
  ApiOutlined,
  AuditOutlined,
  CheckSquareOutlined,
  BarChartOutlined,
} from '@ant-design/icons';
import { useLocation, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../../contexts/AuthContext';
import { RBACUtils } from '../../utils/rbac';

const { Sider } = Layout;

interface SidebarProps {
  collapsed: boolean;
}

interface MenuItem {
  key: string;
  icon: React.ReactNode;
  label: string;
  path?: string;
  children?: MenuItem[];
  roles?: string[];
}

const createMenuItems = (t: any, userRole?: string): MenuItem[] => {
  const baseItems: MenuItem[] = [
    {
      key: 'dashboard',
      icon: <DashboardOutlined />,
      label: t('navigation.dashboard'),
      path: '/dashboard'
    },
    {
      key: 'test-cases',
      icon: <CheckSquareOutlined />,
      label: t('navigation.generateTestCases'),
      path: '/test-cases'
    },
    {
      key: 'generated-testcases',
      icon: <FileTextOutlined />,
      label: t('navigation.generatedTestCases'),
      path: '/generated-testcases'
    },
    {
      key: 'user-stories',
      icon: <FileTextOutlined />,
      label: t('navigation.userStories'),
      path: '/user-stories'
    },
    {
      key: 'projects',
      icon: <ProjectOutlined />,
      label: t('navigation.projects'),
      path: '/projects'
    },
    {
      key: 'admin',
      icon: <TeamOutlined />,
      label: t('navigation.admin'),
      children: [
        {
          key: 'users',
          icon: <UserOutlined />,
          label: t('navigation.users'),
          path: '/admin/users'
        },
        {
          key: 'create-user',
          icon: <UserOutlined />,
          label: t('navigation.createUser'),
          path: '/tenant-management/create-user'
        },
      ]
    },
    {
      key: 'admin',
      icon: <UserOutlined />,
      label: t('navigation.admin'),
      roles: ['tenant_admin', 'super_admin'],
      children: [
        {
          key: 'integrations',
          icon: <ApiOutlined />,
          label: t('navigation.integrations'),
          path: '/admin/integrations'
        },
        {
          key: 'activity-logs',
          icon: <AuditOutlined />,
          label: t('navigation.activityLogs'),
          path: '/admin/activity-logs'
        },
        {
          key: 'reports',
          icon: <BarChartOutlined />,
          label: t('navigation.reports'),
          path: '/admin/reports'
        }
      ]
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: t('navigation.settings'),
      path: '/settings'
    }
  ];

  // Filter menu items based on user role
  if (!userRole) return baseItems;

  return baseItems.filter(item => {
    if (item.path && !RBACUtils.canAccessRoute(userRole, item.path)) {
      return false;
    }
    
    // Filter children if item has them
    if (item.children) {
      item.children = item.children.filter(child => 
        child.path ? RBACUtils.canAccessRoute(userRole, child.path) : true
      );
      // Keep parent if it has accessible children
      return item.children.length > 0;
    }
    
    return true;
  });
};

const Sidebar: React.FC<SidebarProps> = ({ collapsed }) => {
  const { t } = useTranslation();
  const location = useLocation();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { token } = theme.useToken();

  const menuItems = createMenuItems(t, user?.role);

  // Filter menu items recursively based on user role
  const filterMenuItems = (items: MenuItem[]): MenuItem[] => {
    return items.filter(item => {
      if (item.roles && !item.roles.some(role => user?.role === role)) {
        return false;
      }
      
      if (item.children) {
        item.children = filterMenuItems(item.children);
        // Include parent if it has visible children or no role restriction
        return item.children.length > 0 || !item.roles;
      }
      
      return true;
    });
  };

  const filteredMenuItems = filterMenuItems(menuItems);

  // Get selected key based on current path
  const getSelectedKey = () => {
    const path = location.pathname;
    
    // Check top-level items first
    for (const item of menuItems) {
      if (item.path && path.startsWith(item.path)) {
        return [item.key];
      }
      
      // Check children
      if (item.children) {
        for (const child of item.children) {
          if (child.path && path.startsWith(child.path)) {
            return [child.key];
          }
        }
      }
    }
    
    return [];
  };
  
  // Get opened keys for submenus
  const getOpenKeys = () => {
    const path = location.pathname;
    const openKeys: string[] = [];
    
    for (const item of menuItems) {
      if (item.children) {
        for (const child of item.children) {
          if (child.path && path.startsWith(child.path)) {
            openKeys.push(item.key);
            break;
          }
        }
      }
    }
    
    return openKeys;
  };

  const handleMenuClick = ({ key }: { key: string }) => {
    // Find item in top level
    let targetItem = menuItems.find(item => item.key === key);
    
    // If not found, search in children
    if (!targetItem) {
      for (const item of menuItems) {
        if (item.children) {
          targetItem = item.children.find(child => child.key === key);
          if (targetItem) break;
        }
      }
    }
    
    if (targetItem && targetItem.path) {
      navigate(targetItem.path);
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
        defaultOpenKeys={getOpenKeys()}
        onClick={handleMenuClick}
        items={filteredMenuItems.map(item => ({
          key: item.key,
          icon: item.icon,
          label: item.label,
          children: item.children?.map(child => ({
            key: child.key,
            icon: child.icon,
            label: child.label
          }))
        }))}
      />

      {/* User info at bottom */}
      {!collapsed && user && (
        <div style={{
          position: 'absolute',
          bottom: 16,
          left: 16,
          right: 16,
          padding: 12,
          backgroundColor: token.colorBgElevated,
          borderRadius: 8,
          border: `1px solid ${token.colorBorder}`,
          fontSize: 12
        }}>
          <div style={{ fontWeight: 'bold', marginBottom: 4 }}>
            {user.displayName || user.email}
          </div>
          <div style={{ opacity: 0.8 }}>
            {user.role?.replace('_', ' ').toUpperCase()}
          </div>
        </div>
      )}
    </Sider>
  );
};

export default Sidebar;