/**
 * Route guard component for RBAC protection
 */

import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Result, Spin } from 'antd';
import { useAuth } from '../../contexts/AuthContext';
import { RBACUtils } from '../../utils/rbac';

interface RouteGuardProps {
  children: React.ReactNode;
  requiredPermission?: string;
  requiredRole?: string;
  fallbackPath?: string;
}

export const RouteGuard: React.FC<RouteGuardProps> = ({
  children,
  requiredPermission,
  requiredRole,
  fallbackPath = '/unauthorized'
}) => {
  const { user, loading } = useAuth();
  const location = useLocation();

  // Show loading spinner while authentication is being verified
  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh' 
      }}>
        <Spin size="large" />
      </div>
    );
  }

  // Redirect to login if user is not authenticated
  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // Ensure user has a role, redirect if not
  if (!user.role) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  const userRole: string = user.role;

  // Check specific permission if provided
  if (requiredPermission) {
    const permissionParts = requiredPermission.split('_');
    
    if (permissionParts.length >= 2) {
      const action = permissionParts[1].toLowerCase();
      const resource = permissionParts[0].toLowerCase();
      const hasPermission = RBACUtils.canPerformAction(userRole, action, resource);
      if (!hasPermission) {
        return <Navigate to={fallbackPath} replace />;
      }
    }
  }

  // Check minimum role if provided
  if (requiredRole) {
    const hasRole = RBACUtils.canAccessRoute(userRole, location.pathname);
    
    if (!hasRole) {
      return <Navigate to={fallbackPath} replace />;
    }
  }

  // Check route-based permissions
  const canAccessRoute = RBACUtils.canAccessRoute(userRole, location.pathname);
  
  if (!canAccessRoute) {
    return <Navigate to={fallbackPath} replace />;
  }

  // All checks passed, render children
  return <>{children}</>;
};

/**
 * Higher-order component for route protection
 */
export function withRouteGuard(
  Component: React.ComponentType,
  options: Omit<RouteGuardProps, 'children'>
) {
  return function GuardedComponent(props: any) {
    return (
      <RouteGuard {...options}>
        <Component {...props} />
      </RouteGuard>
    );
  };
}

/**
 * Permission-based route guard for specific permissions
 */
export const PermissionGuard: React.FC<{
  children: React.ReactNode;
  permission: string;
  fallback?: React.ReactNode;
}> = ({ children, permission, fallback }) => {
  const { user } = useAuth();

  if (!user) {
    return fallback || <Navigate to="/login" replace />;
  }

  const hasPermission = user.role ? RBACUtils.canPerformAction(
    user.role,
    permission.split('_')[1]?.toLowerCase() || '',
    permission.split('_')[0]?.toLowerCase() || ''
  ) : false;

  if (!hasPermission) {
    return fallback || (
      <Result
        status="403"
        title="Access Denied"
        subTitle="You don't have permission to access this resource."
      />
    );
  }

  return <>{children}</>;
};

/**
 * Role-based route guard for minimum role requirements
 */
export const RoleGuard: React.FC<{
  children: React.ReactNode;
  minimumRole: string;
  fallback?: React.ReactNode;
}> = ({ children, minimumRole, fallback }) => {
  const { user } = useAuth();

  if (!user) {
    return fallback || <Navigate to="/login" replace />;
  }

  const hasMinimumRole = user.role ? RBACUtils.canAccessRoute(user.role, '/admin') : false; // Use admin route as proxy for role check

  if (!hasMinimumRole && minimumRole !== 'viewer') {
    return fallback || (
      <Result
        status="403"
        title="Insufficient Privileges"
        subTitle={`This area requires ${minimumRole} role or higher.`}
      />
    );
  }

  return <>{children}</>;
};

/**
 * Tenant isolation guard to prevent cross-tenant access
 */
export const TenantGuard: React.FC<{
  children: React.ReactNode;
  resourceTenantId?: string;
  fallback?: React.ReactNode;
}> = ({ children, resourceTenantId, fallback }) => {
  const { user } = useAuth();

  if (!user) {
    return fallback || <Navigate to="/login" replace />;
  }

  // If no resource tenant ID provided, assume same tenant
  if (!resourceTenantId) {
    return <>{children}</>;
  }

  const canAccess = RBACUtils.canAccessTenant(
    user.role || '',
    user.tenantId || '',
    resourceTenantId
  );

  if (!canAccess) {
    return fallback || (
      <Result
        status="404"
        title="Resource Not Found"
        subTitle="The requested resource could not be found."
      />
    );
  }

  return <>{children}</>;
};

export default RouteGuard;
