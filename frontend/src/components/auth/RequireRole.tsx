import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Result, Button, Spin } from 'antd';
import { UserRole } from '../../contexts/AuthContext';
import { useAuthRole } from '../../hooks/useAuthRole';

interface RequireRoleProps {
  children: React.ReactNode;
  allowedRoles?: UserRole[];
  minimumRole?: UserRole;
  fallbackPath?: string;
  showUnauthorized?: boolean;
  roles?: UserRole[]; // New prop for simplified usage
}

const RequireRole: React.FC<RequireRoleProps> = ({
  children,
  allowedRoles = [],
  minimumRole,
  fallbackPath = '/403', // Changed default to /403
  showUnauthorized = true,
  roles // New prop for simplified usage
}) => {
  // Use the new auth role hook
  const { 
    hasMinimumRoleAndApproved, 
    canAccessAndApproved, 
    isAuthenticated, 
    isUserApproved,
    currentUser 
  } = useAuthRole();
  const location = useLocation();

  // Use roles prop if provided (for simplified usage)
  const effectiveAllowedRoles = roles || allowedRoles;

  // Show loading state while authentication is being determined
  if (!currentUser && location.pathname !== '/login') {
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
  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  
  // Check if user is approved - if not, they should be redirected to /access-pending
  // by the RequireAuth component, but we'll double-check here
  if (!isUserApproved) {
    return <Navigate to="/access-pending" replace />;
  }

  // Check permissions with our new helper functions
  // that verify both role AND approval status
  let hasPermission = false;

  if (minimumRole) {
    hasPermission = hasMinimumRoleAndApproved(minimumRole);
  } else if (effectiveAllowedRoles.length > 0) {
    hasPermission = canAccessAndApproved(effectiveAllowedRoles);
  } else {
    hasPermission = isUserApproved; // No role restrictions, but still must be approved
  }

  // If user doesn't have required permissions
  if (!hasPermission) {
    if (showUnauthorized) {
      return (
        <Result
          status="403"
          title="403 - Access Denied"
          subTitle={
            !isUserApproved 
              ? "Your account has not been approved yet."
              : `Sorry, you need ${minimumRole 
                  ? `${minimumRole} role or higher` 
                  : `one of these roles: ${effectiveAllowedRoles.join(', ')}`
                } to access this page.`
          }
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