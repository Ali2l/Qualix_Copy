import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import { ProLayout } from '@ant-design/pro-components';
import type { MenuDataItem } from '@ant-design/pro-components';

// Import page components
import { DashboardPage } from './pages/dashboard';
import { GenerateTestCasesPage } from './pages/generate';
import GeneratedTestCasesPage from './pages/generate/GeneratedTestCasesPage';
import { UserStoriesPage } from './pages/user-stories';
import { RequestsManagementPage } from './pages/requests';
import ApiTestPage from './pages/test/ApiTestPage';
import UnauthorizedPage from './pages/error/UnauthorizedPage';
import { RequireAuth, RequireRole, LoginForm, RegisterForm, SignupForm } from './components/auth';
import { AuthProvider, useAuth } from './contexts/AuthContext';

// Menu configuration based on user roles
const getMenuData = (userRole?: string): MenuDataItem[] => {
  const menu: MenuDataItem[] = [];

  // Dashboard - accessible to all authenticated users
  menu.push({
    path: '/dashboard',
    name: 'Dashboard',
    // icon: 'DashboardOutlined',
  });

  // Generate Test Cases - qa_engineer and above
  if (['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin'].includes(userRole || '')) {
    menu.push({
      path: '/generate-testcases',
      name: 'Generate Test Cases',
      // icon: 'RobotOutlined',
    });
  }

  // View User Stories - qa_engineer and above
  if (['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin'].includes(userRole || '')) {
    menu.push({
      path: '/user-stories',
      name: 'View User Stories',
      // icon: 'FileTextOutlined',
    });
  }

  // Requests Management - super_admin only
  if (userRole === 'super_admin') {
    menu.push({
      path: '/requests',
      name: 'Requests Management',
      // icon: 'InboxOutlined',
    });
  }

  // API test page for development (only for admins)
  if (userRole === 'tenant_admin' || userRole === 'super_admin') {
    menu.push({
      path: '/api-test',
      name: 'API Test',
      // icon: 'ApiOutlined',
    });
  }

  return menu;
};

// Main layout component with Ant Design Pro
const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { currentUser, logout } = useAuth();

  // This component should only render when user is authenticated
  // RequireAuth wrapper will handle redirects
  if (!currentUser) {
    return null;
  }

  return (
    <ProLayout
      title="Qualix"
      logo="https://gw.alipayobjects.com/zos/rmsportal/KDpgvguMpGfqaHPjicRK.svg"
      layout="mix"
      navTheme="light"
      fixSiderbar
      fixedHeader
      location={{
        pathname: location.pathname,
      }}
      menuDataRender={() => getMenuData(currentUser.role)}
      menuItemRender={(item, dom) => (
        <a
          onClick={() => {
            if (item.path) {
              navigate(item.path);
            }
          }}
        >
          {dom}
        </a>
      )}
      avatarProps={{
        src: currentUser.photoURL || undefined,
        title: currentUser.displayName || currentUser.email || 'User',
        size: 'small',
      }}
      actionsRender={() => [
        <div key="user-info" style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <span>Welcome, {currentUser.displayName || currentUser.email} ({currentUser.role})</span>
          <a onClick={() => logout()}>Logout</a>
        </div>
      ]}
    >
      {children}
    </ProLayout>
  );
};



// Main App component
const App: React.FC = () => {
  return (
    <ConfigProvider>
      <AuthProvider>
        <Router>
          <Routes>
            {/* Public routes */}
            <Route path="/login" element={<LoginForm />} />
            <Route path="/register" element={<RegisterForm />} />
            <Route path="/signup" element={<SignupForm />} />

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

                    {/* Requests Management - accessible to super_admin only */}
                    <Route path="/requests" element={
                      <RequireRole allowedRoles={['super_admin']}>
                        <RequestsManagementPage />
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