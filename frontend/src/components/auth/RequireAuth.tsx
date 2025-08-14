import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Spin } from 'antd';
import { useAuth } from '../../contexts/AuthContext';

interface RequireAuthProps {
  children: React.ReactNode;
  redirectTo?: string;
  requireApproval?: boolean;
}

const RequireAuth: React.FC<RequireAuthProps> = ({ 
  children, 
  redirectTo = '/login',
  requireApproval = true
}) => {
  const { currentUser, loading, isApproved } = useAuth();
  const location = useLocation();

  // Show loading spinner while authentication is being determined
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

  // Redirect to login if not authenticated, preserving the intended destination
  if (!currentUser) {
    return (
      <Navigate 
        to={redirectTo} 
        state={{ from: location }} 
        replace 
      />
    );
  }
  
  // Enforce password change first if required
  if (currentUser?.mustChangePassword && !location.pathname.includes('/change-password')) {
    return <Navigate to="/change-password" replace />;
  }

  // Redirect to access-pending page if user is not approved and the route requires approval
  if (requireApproval && !isApproved()) {
    // Don't redirect if already on the access-pending page to avoid redirect loops
    if (!location.pathname.includes('/access-pending')) {
      console.log('User not approved, redirecting to access-pending page');
      return <Navigate to="/access-pending" replace />;
    }
  }

  return <>{children}</>;
};

export default RequireAuth;