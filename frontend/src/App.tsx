import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import { ProLayout } from '@ant-design/pro-components';
import type { MenuDataItem } from '@ant-design/pro-components';

// Import page components
import { DashboardPage } from './pages/dashboard';
import { GenerateTestCasesPage } from './pages/generate';
import { UserStoriesPage } from './pages/user-stories';
import { RequestsManagementPage } from './pages/requests';
import ApiTestPage from './pages/test/ApiTestPage';
import { RequireAuth, RequireRole, LoginForm, RegisterForm } from './components/auth';
import { AuthProvider, useAuth } from './contexts/AuthContext';

// Menu configuration based on user roles
const getMenuData = (userRole?: string): MenuDataItem[] => {
  const baseMenu: MenuDataItem[] = [
    {
      path: '/dashboard',
      name: 'Dashboard',
      // icon: 'DashboardOutlined',
    },
    {
      path: '/generate-testcases',
      name: 'Generate Test Cases',
      // icon: 'RobotOutlined',
    },
    {
      path: '/user-stories',
      name: 'View User Stories',
      // icon: 'FileTextOutlined',
    },
    {
      path: '/requests',
      name: 'Requests Management',
      // icon: 'InboxOutlined',
    },
  ];

  // Add API test page for development (only for admins)
  if (userRole === 'tenant_admin' || userRole === 'super_admin') {
    baseMenu.push({
      path: '/api-test',
      name: 'API Test',
      // icon: 'ApiOutlined',
    });
  }

  return baseMenu;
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
        title: currentUser.email || 'User',
        size: 'small',
      }}
      actionsRender={() => [
        <div key="user-info" style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <span>Welcome, {currentUser.email} ({currentUser.role})</span>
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

            {/* Protected routes with layout */}
            <Route path="/*" element={
              <RequireAuth>
                <AppLayout>
                  <Routes>
                    {/* Default redirect */}
                    <Route path="/" element={<Navigate to="/dashboard" replace />} />

                    {/* Dashboard - accessible to qa_engineer and above */}
                    <Route path="/dashboard" element={
                      <RequireRole allowedRoles={['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <DashboardPage />
                      </RequireRole>
                    } />

                    {/* Generate Test Cases - accessible to qa_engineer and above */}
                    <Route path="/generate-testcases" element={
                      <RequireRole allowedRoles={['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <GenerateTestCasesPage />
                      </RequireRole>
                    } />

                    {/* View User Stories - accessible to qa_engineer and above */}
                    <Route path="/user-stories" element={
                      <RequireRole allowedRoles={['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                        <UserStoriesPage />
                      </RequireRole>
                    } />

                    {/* Requests Management - accessible to all authenticated users */}
                    <Route path="/requests" element={<RequestsManagementPage />} />

                    {/* API Test Page - for development (admin only) */}
                    <Route path="/api-test" element={
                      <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                        <ApiTestPage />
                      </RequireRole>
                    } />

                    {/* Unauthorized access page */}
                    <Route
                      path="/unauthorized"
                      element={
                        <div className="unauthorized-page">
                          <div>
                            <h2>Unauthorized</h2>
                            <p>You don't have permission to access this page.</p>
                          </div>
                        </div>
                      }
                    />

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