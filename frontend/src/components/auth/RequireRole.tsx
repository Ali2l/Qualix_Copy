import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Result, Button, Spin } from 'antd';
import { useAuth, UserRole } from '../../contexts/AuthContext';

interface RequireRoleProps {
  children: React.ReactNode;
  allowedRoles?: UserRole[];
  minimumRole?: UserRole;
  fallbackPath?: string;
  showUnauthorized?: boolean;
}

const RequireRole: React.FC<RequireRoleProps> = ({
  children,
  allowedRoles = [],
  minimumRole,
  fallbackPath = '/dashboard',
  showUnauthorized = true
}) => {
  const { currentUser, loading, canAccess, hasMinimumRole } = useAuth();
  const location = useLocation();

  // Show loading state while authentication is being determined
  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        minHeight: '100vh' 
      }}>
        <Spin size="large" />
      </div>
    );
  }

  // Redirect to login if not authenticated
  if (!currentUser) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // Check permissions
  let hasPermission = false;

  if (minimumRole) {
    hasPermission = hasMinimumRole(minimumRole);
  } else if (allowedRoles.length > 0) {
    hasPermission = canAccess(allowedRoles);
  } else {
    hasPermission = true; // No restrictions
  }

  // If user doesn't have required permissions
  if (!hasPermission) {
    if (showUnauthorized) {
      return (
        <Result
          status="403"
          title="403 - Access Denied"
          subTitle={`Sorry, you need ${minimumRole ? `${minimumRole} role or higher` : `one of these roles: ${allowedRoles.join(', ')}`} to access this page.`}
          extra={[
            <Button key="back" onClick={() => window.history.back()}>
              Go Back
            </Button>,
            <Button key="dashboard" type="primary" onClick={() => window.location.href = '/dashboard'}>
              Go to Dashboard
            </Button>
          ]}
        />
      );
    } else {
      return <Navigate to={fallbackPath} replace />;
    }
  }

  return <>{children}</>;
};

export default RequireRole;