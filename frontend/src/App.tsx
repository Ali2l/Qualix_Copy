import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import { ProLayout } from '@ant-design/pro-components';
import type { MenuDataItem } from '@ant-design/pro-components';

// Import page components
import { ProjectsListPage, ProjectDetailPage, CreateProjectPage } from './pages/projects';
import { StoriesListPage, StoryDetailPage, CreateStoryPage } from './pages/stories';
import { TestCasesListPage, TestCaseDetailPage, TestCaseReviewPage } from './pages/testcases';
import { AdminDashboardPage } from './pages/admin';
import ApiTestPage from './pages/test/ApiTestPage';
import { RequireAuth, RequireRole, LoginForm, RegisterForm } from './components/auth';
import { AuthProvider, useAuth } from './contexts/AuthContext';

// Menu configuration based on user roles
const getMenuData = (userRole?: string): MenuDataItem[] => {
  const baseMenu: MenuDataItem[] = [
    {
      path: '/projects',
      name: 'Projects',
      icon: 'ProjectOutlined',
    },
  ];

  // Add role-specific menu items
  if (userRole === 'qa_engineer' || userRole === 'project_manager' || userRole === 'tenant_admin' || userRole === 'super_admin') {
    baseMenu.push({
      path: '/stories',
      name: 'User Stories',
      icon: 'FileTextOutlined',
    });
  }

  if (userRole === 'project_manager' || userRole === 'tenant_admin' || userRole === 'super_admin') {
    baseMenu.push({
      path: '/testcases',
      name: 'Test Cases',
      icon: 'CheckSquareOutlined',
      children: [
        {
          path: '/testcases',
          name: 'All Test Cases',
        },
        {
          path: '/testcases/review',
          name: 'Review Queue',
        }
      ]
    });
  }

  if (userRole === 'tenant_admin' || userRole === 'super_admin') {
    baseMenu.push({
      path: '/admin',
      name: 'Administration',
      icon: 'SettingOutlined',
    });
  }

  // Add API test page for development
  baseMenu.push({
    path: '/api-test',
    name: 'API Test',
    icon: 'ApiOutlined',
  });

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
                <Route path="/" element={<Navigate to="/projects" replace />} />
                
                {/* Projects - accessible to all authenticated users */}
                <Route path="/projects" element={<ProjectsListPage />} />
                <Route path="/projects/create" element={
                  <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                    <CreateProjectPage />
                  </RequireRole>
                } />
                <Route path="/projects/:id" element={<ProjectDetailPage />} />
                
                {/* User Stories - accessible to QA engineers and above */}
                <Route path="/stories" element={
                  <RequireRole allowedRoles={['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                    <StoriesListPage />
                  </RequireRole>
                } />
                <Route path="/stories/create" element={
                  <RequireRole allowedRoles={['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                    <CreateStoryPage />
                  </RequireRole>
                } />
                <Route path="/stories/:id" element={
                  <RequireRole allowedRoles={['qa_engineer', 'project_manager', 'tenant_admin', 'super_admin']}>
                    <StoryDetailPage />
                  </RequireRole>
                } />
                
                {/* Test Cases - accessible to project managers and above */}
                <Route path="/testcases" element={
                  <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                    <TestCasesListPage />
                  </RequireRole>
                } />
                <Route path="/testcases/review" element={
                  <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                    <TestCaseReviewPage />
                  </RequireRole>
                } />
                <Route path="/testcases/:id" element={
                  <RequireRole allowedRoles={['project_manager', 'tenant_admin', 'super_admin']}>
                    <TestCaseDetailPage />
                  </RequireRole>
                } />
                
                {/* Admin - accessible to tenant and super admins */}
                <Route path="/admin" element={
                  <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
                    <AdminDashboardPage />
                  </RequireRole>
                } />
                
                {/* API Test Page - for development */}
                <Route path="/api-test" element={<ApiTestPage />} />
                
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