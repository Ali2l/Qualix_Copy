import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { ConfigProvider, theme, Dropdown, Avatar } from 'antd';
import { ProLayout, DefaultFooter } from '@ant-design/pro-components';
import type { MenuDataItem } from '@ant-design/pro-components';
import type { MenuProps } from 'antd';
import { ThemeProvider, useTheme } from './contexts/ThemeContext';
import ThemeSwitch from './components/ThemeSwitch';
import { 
  DashboardOutlined, 
  RobotOutlined, 
  FileTextOutlined, 
  InboxOutlined, 
  UserOutlined, 
  LogoutOutlined,
  TeamOutlined
} from '@ant-design/icons';

// Import page components
import { DashboardPage } from './pages/dashboard';
import { GenerateTestCasesPage } from './pages/generate';
import GeneratedTestCasesPage from './pages/generate/GeneratedTestCasesPage';
import { UserStoriesPage } from './pages/user-stories';
import { UserApprovalPage } from './pages/admin';
import AdminCreateTenantPage from './pages/admin/AdminCreateTenantPage';
import ChangePasswordPage from './pages/auth/ChangePasswordPage';
import ApiTestPage from './pages/test/ApiTestPage';
import UnauthorizedPage from './pages/error/UnauthorizedPage';
import { AccessPendingPage } from './pages/access-pending';
import { RequireAuth, RequireRole, LoginForm, RegisterForm } from './components/auth';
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

// Menu configuration based on user roles
const getMenuData = (userRole?: string): MenuDataItem[] => {
  const menu: MenuDataItem[] = [];

  // Dashboard - accessible to all authenticated users
  menu.push({
    path: '/dashboard',
    name: 'Dashboard',
    icon: <DashboardOutlined />,
  });

  // Generate Test Cases - qa_engineer and above
  if (['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin'].includes(userRole || '')) {
    menu.push({
      path: '/generate-testcases',
      name: 'Generate Test Cases',
      icon: <RobotOutlined />,
    });
  }

  // View User Stories - qa_engineer and above
  if (['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin'].includes(userRole || '')) {
    menu.push({
      path: '/user-stories',
      name: 'View User Stories',
      icon: <FileTextOutlined />,
    });
  }

  // User Approval - super_admin only
  if (userRole === 'super_admin') {
    menu.push({
      path: '/user-approval',
      name: 'User Approval',
      icon: <TeamOutlined />,
    });
    menu.push({
      path: '/admin/create-tenant',
      name: 'Create Tenant',
      icon: <InboxOutlined />,
    });
  }
  
  // API test page removed as requested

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
    items: userMenuItems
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
      actionsRender={() => [
        <ThemeSwitch key="theme-switch" />,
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
  const { defaultAlgorithm, darkAlgorithm } = theme;

  return (
    <ConfigProvider
      theme={{
        algorithm: isDarkMode ? darkAlgorithm : defaultAlgorithm,
        token: {
          colorPrimary: '#1890ff',
        },
      }}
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
                      <RequireRole minimumRole="qa_engineer">
                        <GenerateTestCasesPage />
                      </RequireRole>
                    } />

                    {/* Generated Test Cases - accessible to qa_engineer and above */}
                    <Route path="/generated-testcases" element={
                      <RequireRole minimumRole="qa_engineer">
                        <GeneratedTestCasesPage />
                      </RequireRole>
                    } />

                    {/* View User Stories - accessible to qa_engineer and above */}
                    <Route path="/user-stories" element={
                      <RequireRole minimumRole="qa_engineer">
                        <UserStoriesPage />
                      </RequireRole>
                    } />

                    {/* User Approval - accessible to super_admin only */}
                    <Route path="/user-approval" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <UserApprovalPage />
                      </RequireRole>
                    } />

                    {/* Create Tenant - super_admin only */}
                    <Route path="/admin/create-tenant" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <AdminCreateTenantPage />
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