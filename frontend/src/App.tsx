import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { ConfigProvider, Dropdown, Avatar } from 'antd';
import { DefaultFooter, ProLayout } from '@ant-design/pro-components';
import { useTranslation } from 'react-i18next';
import type { MenuDataItem } from '@ant-design/pro-components';
import type { MenuProps } from 'antd';
import { ThemeProvider, useTheme } from './contexts/ThemeContext';
import ThemeToggle from './components/common/ThemeToggle';
import LanguageSwitcher from './components/common/LanguageSwitcher';
import { getThemeConfig } from './styles/theme';
import './styles/rtl.css';
import './i18n';
import {
  DashboardOutlined,
  RobotOutlined,
  FileTextOutlined,
  UserOutlined,
  LogoutOutlined,
  TeamOutlined,
  UserAddOutlined,
  SafetyOutlined,
  ApiOutlined,
  SettingOutlined,
  BarChartOutlined,
  QuestionCircleOutlined,
  BranchesOutlined,
} from '@ant-design/icons';

// Import page components
import { DashboardPage } from './pages/dashboard';
import { GenerateTestCasesPage } from './pages/generate';
import GeneratedTestCasesPage from './pages/generate/GeneratedTestCasesPage';
import { UserStoriesPage } from './pages/user-stories';
import { TenantsPage, AdminDashboardPage } from './pages/admin';
import ProfilePage from './pages/profile/ProfilePage';
import ChangePasswordPage from './pages/auth/ChangePasswordPage';
import ApiTestPage from './pages/test/ApiTestPage';
import UnauthorizedPage from './pages/error/UnauthorizedPage';
import { AccessPendingPage } from './pages/access-pending';

// Import new page components
import { UsersListPage, CreateUserPage, UserPermissionsPage } from './pages/users-management';
import { TenantListPage, CreateTenantPage } from './pages/tenant-management';
import TenantViewPage from './pages/tenant-management/TenantViewPage';
import TenantEditPage from './pages/tenant-management/TenantEditPage';
import { AIProvidersPage, DevToolsPage } from './pages/api-integrations';
import SettingsPage from './pages/settings/SettingsPage';
import GeneralSettingsPage from './pages/settings/GeneralSettingsPage';
import AIModelsSettingsPage from './pages/settings/AIModelsSettingsPage';
import SecuritySettingsPage from './pages/settings/SecuritySettingsPage';
import SystemSettingsPage from './pages/settings/SystemSettingsPage';
import SupportPage from './pages/support/SupportPage';
import ReportsPage from './pages/reports/ReportsPage';
import SearchResultsPage from './pages/search/SearchResultsPage';
import ActivityLogsPage from './pages/admin/ActivityLogsPage';
import ProjectSummariesPage from './pages/ProjectSummariesPage';

import { RequireAuth, RequireRole, LoginForm, RegisterForm } from './components/auth';
import GlobalSearchBar from './components/search/GlobalSearchBar';
import { AuthProvider, useAuth } from './contexts/AuthContext';

// Footer component
const QualixFooter: React.FC = () => {
  return (
    <DefaultFooter
      copyright={`${new Date().getFullYear()} Qualix - Test Automation Platform`}
      links={[
        {
          key: 'github',
          title: 'GitHub',
          href: 'https://github.com',
          blankTarget: true,
        },
        {
          key: 'documentation',
          title: 'Documentation',
          href: '#/docs',
          blankTarget: true,
        },
        {
          key: 'support',
          title: 'Support',
          href: '#/support',
          blankTarget: true,
        },
      ]}
    />
  );
};

// Helper function to check if user has access to specific features
const hasAccess = (userRole: string, requiredRoles: string[]) => {
  return requiredRoles.includes(userRole);
};


// Menu configuration based on user roles
const getMenuData = (userRole?: string): MenuDataItem[] => {
  const menu: MenuDataItem[] = [];
  const role = userRole || 'viewer';

  // Dashboard - accessible to all authenticated users
  menu.push({
    path: '/dashboard',
    name: 'Dashboard',
    icon: <DashboardOutlined />,
  });

  // AI Test Generation - qa_engineer and above
  if (hasAccess(role, ['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin'])) {
    menu.push({
      path: '/generate-testcases',
      name: 'AI Test Generation',
      icon: <RobotOutlined />,
    });
  }

  // User Stories - qa_engineer and above
  if (hasAccess(role, ['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin'])) {
    menu.push({
      path: '/user-stories',
      name: 'User Stories',
      icon: <FileTextOutlined />,
    });
  }

  // Projects - super_admin only (for cross-tenant project summaries)
  if (hasAccess(role, ['super_admin'])) {
    menu.push({
      path: '/projects',
      name: 'Projects',
      icon: <BranchesOutlined />,
    });
  }

  // Admin Dashboard - super_admin only
  if (hasAccess(role, ['super_admin'])) {
    menu.push({
      path: '/admin/dashboard',
      name: 'Admin Dashboard',
      icon: <DashboardOutlined />,
    });
  }

  // Users Management - tenant_admin and above
  if (hasAccess(role, ['tenant_admin', 'super_admin'])) {
    menu.push({
      path: '/users-management',
      name: 'Users Management',
      icon: <TeamOutlined />,
      children: [
        {
          path: '/users-management/users',
          name: 'Users List',
          icon: <UserOutlined />,
        },
        {
          path: '/users-management/create-user',
          name: 'Create User',
          icon: <UserAddOutlined />,
        },
        {
          path: '/users-management/permissions',
          name: 'User Permissions',
          icon: <SafetyOutlined />,
        },
      ],
    });
  }

  // Tenant Management - super_admin only
  if (hasAccess(role, ['super_admin'])) {
    menu.push({
      path: '/tenant-management',
      name: 'Tenant Management',
      icon: <BranchesOutlined />,
      children: [
        {
          path: '/tenant-management/list',
          name: 'Tenant List',
          icon: <TeamOutlined />,
        },
        {
          path: '/tenant-management/create',
          name: 'Create Tenant',
          icon: <UserAddOutlined />,
        },
      ],
    });
  }

  // API Integrations - project_manager and above
  if (hasAccess(role, ['project_manager', 'tenant_admin', 'super_admin'])) {
    menu.push({
      path: '/api-integrations',
      name: 'API Integrations',
      icon: <ApiOutlined />,
      children: [
        {
          path: '/api-integrations/ai-providers',
          name: 'AI Providers',
          icon: <RobotOutlined />,
        },
        {
          path: '/api-integrations/dev-tools',
          name: 'Dev Tools',
          icon: <BranchesOutlined />,
        },
      ],
    });
  }

  // Profile - all authenticated users
  menu.push({
    path: '/profile',
    name: 'Profile',
    icon: <UserOutlined />,
  });

  // Settings - all authenticated users
  menu.push({
    path: '/settings',
    name: 'Settings',
    icon: <SettingOutlined />,
    children: [
      {
        path: '/settings/general',
        name: 'General',
        icon: <SettingOutlined />,
      },
      {
        path: '/settings/ai-models',
        name: 'AI Models',
        icon: <RobotOutlined />,
      },
      {
        path: '/settings/security',
        name: 'Security & Privacy',
        icon: <SafetyOutlined />,
      },
      {
        path: '/settings/system',
        name: 'System',
        icon: <SettingOutlined />,
      },
    ],
  });

  // Reports & Analytics - project_manager and above
  if (hasAccess(role, ['project_manager', 'tenant_admin', 'super_admin'])) {
    menu.push({
      path: '/reports',
      name: 'Reports & Analytics',
      icon: <BarChartOutlined />,
    });
  }

  // Support - all authenticated users
  menu.push({
    path: '/support',
    name: 'Support',
    icon: <QuestionCircleOutlined />,
  });

  return menu;
};

// Main layout component with Ant Design Pro
const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { currentUser, logout } = useAuth();
  const { theme: currentTheme } = useTheme();

  // This component should only render when user is authenticated
  // RequireAuth wrapper will handle redirects
  if (!currentUser) {
    return null;
  }

  // Define dropdown menu items
  const userMenuItems: MenuProps['items'] = [
    {
      key: 'profile',
      label: 'Profile',
      icon: <UserOutlined />,
    },
    {
      key: 'role',
      label: `Role: ${currentUser.role}`,
      disabled: true,
    },
    {
      type: 'divider'
    },
    {
      key: 'logout',
      label: 'Logout',
      icon: <LogoutOutlined />,
      danger: true,
      onClick: () => logout()
    },
  ];

  const userDropdownMenuProps: MenuProps = {
    items: userMenuItems,
    onClick: ({ key }) => {
      if (key === 'profile') {
        navigate('/profile');
      }
      if (key === 'logout') logout();
    },
  };

  return (
    <ProLayout
      title="Qualix"
      logo="https://gw.alipayobjects.com/zos/rmsportal/KDpgvguMpGfqaHPjicRK.svg"
      layout="mix"
      navTheme={currentTheme === 'dark' ? 'realDark' : 'light'}
      contentWidth="Fluid"
      fixedHeader
      fixSiderbar
      siderMenuType="sub"
      location={{
        pathname: location.pathname,
      }}
      menuDataRender={() => getMenuData(currentUser.role)}
      menuItemRender={(item, dom) => (
        <a
          href={item.path || '#'}
          onClick={(e) => {
            e.preventDefault();
            if (item.path) {
              navigate(item.path);
            }
          }}
        >
          {dom}
        </a>
      )}
      breadcrumbRender={(routers = []) => {
        return routers.map((router) => ({
          title: router.breadcrumbName || 'Page',
          path: router.path,
        }));
      }}
      itemRender={(route, params, routes, paths) => {
        const isLast = routes.indexOf(route) === routes.length - 1;
        return isLast ? (
          <span>{route.title}</span>
        ) : (
          <button
            type="button"
            style={{
              background: 'none',
              border: 'none',
              color: '#1890ff',
              cursor: 'pointer',
              padding: 0
            }}
            onClick={() => navigate(route.path || '/')}
          >
            {route.title}
          </button>
        );
      }}
      actionsRender={() => [
        <div key="search-bar" style={{ minWidth: 300, marginRight: 16 }}>
          <GlobalSearchBar size="small" placeholder="Search..." />
        </div>,
        <ThemeToggle key="theme-toggle" size="large" />,
        <LanguageSwitcher key="language-switcher" size="middle" />,
        <Dropdown key="user-dropdown" menu={userDropdownMenuProps} placement="bottomRight" arrow>
          <span style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Avatar src={currentUser.photoURL} icon={!currentUser.photoURL && <UserOutlined />} size="small" />
            <span>{currentUser.displayName || currentUser.email}</span>
          </span>
        </Dropdown>
      ]}
      footerRender={() => <QualixFooter />}
    >
      {children}
    </ProLayout>
  );
};



// Main App component
const App: React.FC = () => {
  return (
    <ThemeProvider>
      <AppWithTheme />
    </ThemeProvider>
  );
};

const AppWithTheme: React.FC = () => {
  const { isDarkMode } = useTheme();
  const themeConfig = getThemeConfig(isDarkMode);
  const { i18n } = useTranslation();

  return (
    <ConfigProvider
      theme={themeConfig}
      direction={i18n.language === 'ar' ? 'rtl' : 'ltr'}
    >
      <AuthProvider>
        <Router>
          <Routes>
            {/* Public routes */}
            <Route path="/login" element={<LoginForm />} />
            <Route path="/register" element={<RegisterForm />} />
            {/* Removed redundant /signup route */}
            <Route path="/access-pending" element={<AccessPendingPage />} />
            <Route path="/change-password" element={
              <RequireAuth requireApproval={false}>
                <ChangePasswordPage />
              </RequireAuth>
            } />

            {/* Protected routes with layout */}
            <Route path="/*" element={
              <RequireAuth>
                <AppLayout>
                  <Routes>
                    {/* Default redirect */}
                    <Route path="/" element={<Navigate to="/dashboard" replace />} />

                    {/* Dashboard - accessible to all authenticated users */}
                    <Route path="/dashboard" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <DashboardPage />
                      </RequireRole>
                    } />

                    {/* Generate Test Cases - accessible to qa_engineer and above */}
                    <Route path="/generate-testcases" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <GenerateTestCasesPage />
                      </RequireRole>
                    } />

                    {/* Generated Test Cases - accessible to qa_engineer and above */}
                    <Route path="/generated-testcases" element={
                      <RequireRole minimumRole="qa_engineer">
                        <GeneratedTestCasesPage />
                      </RequireRole>
                    } />

                    {/* User Stories - accessible to qa_engineer and above */}
                    <Route path="/user-stories" element={
                      <RequireRole minimumRole="qa_engineer">
                        <UserStoriesPage />
                      </RequireRole>
                    } />

                    {/* Projects - super_admin only (for cross-tenant project summaries) */}
                    <Route path="/projects" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <ProjectSummariesPage />
                      </RequireRole>
                    } />

                    {/* Admin Dashboard - super_admin only */}
                    <Route path="/admin/dashboard" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <AdminDashboardPage />
                      </RequireRole>
                    } />

                    {/* Tenants - super_admin only */}
                    <Route path="/admin/tenants" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <TenantsPage />
                      </RequireRole>
                    } />

                    {/* Activity Logs - tenant_admin and super_admin only */}
                    <Route path="/admin/activity-logs" element={
                      <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                        <ActivityLogsPage />
                      </RequireRole>
                    } />

                    {/* Users Management Routes - tenant_admin and above */}
                    <Route path="/users-management/users" element={
                      <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                        <UsersListPage />
                      </RequireRole>
                    } />
                    <Route path="/users-management/create-user" element={
                      <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                        <CreateUserPage />
                      </RequireRole>
                    } />
                    <Route path="/users-management/permissions" element={
                      <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                        <UserPermissionsPage />
                      </RequireRole>
                    } />

                    {/* Tenant Management Routes - super_admin only */}
                    <Route path="/tenant-management/list" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <TenantListPage />
                      </RequireRole>
                    } />
                    <Route path="/tenant-management/create" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <CreateTenantPage />
                      </RequireRole>
                    } />
                    <Route path="/tenant-management/view/:tenantId" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <TenantViewPage />
                      </RequireRole>
                    } />
                    <Route path="/tenant-management/edit/:tenantId" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <TenantEditPage />
                      </RequireRole>
                    } />

                    {/* API Integrations Routes - project_manager and above */}
                    <Route path="/api-integrations/ai-providers/*" element={
                      <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                        <AIProvidersPage />
                      </RequireRole>
                    } />
                    <Route path="/api-integrations/dev-tools/*" element={
                      <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                        <DevToolsPage />
                      </RequireRole>
                    } />

                    {/* Settings Routes - separated sub-pages */}
                    <Route path="/settings" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <SettingsPage />
                      </RequireRole>
                    } />
                    <Route path="/settings/general" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <GeneralSettingsPage />
                      </RequireRole>
                    } />
                    <Route path="/settings/ai-models" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <AIModelsSettingsPage />
                      </RequireRole>
                    } />
                    <Route path="/settings/security" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <SecuritySettingsPage />
                      </RequireRole>
                    } />
                    <Route path="/settings/system" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <SystemSettingsPage />
                      </RequireRole>
                    } />

                    {/* Reports & Analytics - project_manager and above */}
                    <Route path="/reports" element={
                      <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                        <ReportsPage />
                      </RequireRole>
                    } />

                    {/* Support - all authenticated users */}
                    <Route path="/support" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <SupportPage />
                      </RequireRole>
                    } />

                    {/* Search Results - all authenticated users */}
                    <Route path="/search" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <SearchResultsPage />
                      </RequireRole>
                    } />

                    {/* Profile - all authenticated users */}
                    <Route path="/profile" element={
                      <RequireRole allowedRoles={['viewer', 'qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <ProfilePage />
                      </RequireRole>
                    } />

                    {/* API Test Page - for development (admin only) */}
                    <Route path="/api-test" element={
                      <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                        <ApiTestPage />
                      </RequireRole>
                    } />

                    {/* Unauthorized access page */}
                    <Route path="/403" element={<UnauthorizedPage />} />
                    <Route path="/unauthorized" element={<UnauthorizedPage />} />

                    {/* 404 fallback */}
                    <Route
                      path="*"
                      element={
                        <div className="page-content">
                          <h1>Page Not Found</h1>
                          <p>The page you're looking for doesn't exist.</p>
                        </div>
                      }
                    />
                  </Routes>
                </AppLayout>
              </RequireAuth>
            } />
          </Routes>
        </Router>
      </AuthProvider>
    </ConfigProvider>
  );
};

export default App;