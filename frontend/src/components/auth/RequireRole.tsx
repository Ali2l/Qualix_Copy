import React from 'react';
import { Navigate } from 'react-router-dom';
import { Result, Button } from 'antd';
import { useAuth, UserRole } from '../../contexts/AuthContext';

interface RequireRoleProps {
  children: React.ReactNode;
  requiredRole?: UserRole;
  allowedRoles?: UserRole[];
  fallbackPath?: string;
  showUnauthorized?: boolean;
}

const RequireRole: React.FC<RequireRoleProps> = ({
  children,
  requiredRole,
  allowedRoles = [],
  fallbackPath = '/projects',
  showUnauthorized = true
}) => {
  const { currentUser, loading } = useAuth();

  // Show loading state while authentication is being determined
  if (loading) {
    return <div>Loading...</div>;
  }

  // Redirect to login if not authenticated
  if (!currentUser) {
    return <Navigate to="/login" replace />;
  }

  // Check if user has the required role
  const hasRequiredRole = requiredRole ? currentUser.role === requiredRole : true;
  
  // Check if user has any of the allowed roles
  const hasAllowedRole = allowedRoles.length > 0 
    ? allowedRoles.includes(currentUser.role as UserRole)
    : true;

  // If user doesn't have required permissions
  if (!hasRequiredRole || !hasAllowedRole) {
    if (showUnauthorized) {
      return (
        <Result
          status="403"
          title="403"
          subTitle="Sorry, you are not authorized to access this page."
          extra={
            <Button type="primary" onClick={() => window.history.back()}>
              Go Back
            </Button>
          }
        />
      );
    } else {
      return <Navigate to={fallbackPath} replace />;
    }
  }

  return <>{children}</>;
};

export default RequireRole;