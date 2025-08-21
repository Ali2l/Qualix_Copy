/**
 * Component-level permission wrapper for RBAC
 */

import React from 'react';
import { Tooltip, Button } from 'antd';
import { useAuth } from '../../contexts/AuthContext';
import { RBACUtils, PermissionMatrix, RoleHierarchy } from '../../utils/rbac';

interface PermissionWrapperProps {
  children: React.ReactNode;
  permission?: string;
  role?: string;
  action?: string;
  resource?: string;
  fallback?: React.ReactNode;
  showTooltip?: boolean;
  tooltipMessage?: string;
  hideIfNoAccess?: boolean;
}

/**
 * Wrapper component that conditionally renders children based on permissions
 */
export const PermissionWrapper: React.FC<PermissionWrapperProps> = ({
  children,
  permission,
  role,
  action,
  resource,
  fallback = null,
  showTooltip = true,
  tooltipMessage,
  hideIfNoAccess = false
}) => {
  const { user } = useAuth();

  if (!user) {
    return hideIfNoAccess ? null : (fallback as React.ReactElement);
  }

  let hasAccess = true;

  // Check specific permission
  // Check if user has permission
  const hasPermission = user.role && permission ? PermissionMatrix.hasPermission(user.role, permission) : false;
  
  // Check if user can perform this action on this resource
  const canPerformAction = user.role && action && resource ? RBACUtils.canPerformAction(user.role, action, resource) : false;
  
  // Check role access if applicable
  const hasRoleAccess = user.role && role ? RoleHierarchy.hasMinimumRole(user.role, role) : true; // Simplified role check

  if (permission && user.role) {
    hasAccess = hasPermission;
  } else if (action && resource && user.role) {
    hasAccess = canPerformAction;
  } else if (role && user.role) {
    hasAccess = hasRoleAccess;
  }

  // Hide component if no access and hideIfNoAccess is true
  if (!hasAccess && hideIfNoAccess) {
    return null;
  }

  // Show fallback if no access
  if (!hasAccess) {
    if (showTooltip && React.isValidElement(children)) {
      const message = tooltipMessage || 'Insufficient permissions';
      return (
        <Tooltip title={message}>
          <span style={{ opacity: 0.5, cursor: 'not-allowed' }}>
            {React.cloneElement(children as React.ReactElement, {
              disabled: true,
              onClick: undefined
            })}
          </span>
        </Tooltip>
      );
    }
    return fallback as React.ReactElement;
  }

  // Render children if access is granted
  return <>{children}</>;
};

/**
 * Button component with built-in permission checking
 */
export interface PermissionButtonProps {
  permission?: string;
  action?: string;
  resource?: string;
  children: React.ReactNode;
  onClick?: () => void;
  type?: 'primary' | 'default' | 'dashed' | 'link' | 'text';
  disabled?: boolean;
  loading?: boolean;
  size?: 'small' | 'middle' | 'large';
  className?: string;
  icon?: React.ReactNode;
  hideIfNoAccess?: boolean;
  tooltipMessage?: string;
}

export const PermissionButton: React.FC<PermissionButtonProps> = ({
  permission,
  action,
  resource,
  children,
  onClick,
  hideIfNoAccess = false,
  tooltipMessage,
  ...buttonProps
}) => {
  const { user } = useAuth();

  if (!user) {
    return hideIfNoAccess ? null : (
      <Button {...buttonProps} disabled>
        {children}
      </Button>
    );
  }

  let hasAccess = true;

  if (permission && user.role) {
    hasAccess = PermissionMatrix.hasPermission(user.role, permission);
  } else if (action && resource && user.role) {
    hasAccess = RBACUtils.canPerformAction(user.role, action, resource);
  } else if ((permission || (action && resource)) && !user.role) {
    hasAccess = false;
  }

  if (!hasAccess && hideIfNoAccess) {
    return null;
  }

  if (!hasAccess) {
    const message = tooltipMessage || 'Insufficient permissions';
    return (
      <Tooltip title={message}>
        <Button {...buttonProps} disabled onClick={undefined}>
          {children}
        </Button>
      </Tooltip>
    );
  }

  return (
    <Button {...buttonProps} onClick={onClick}>
      {children}
    </Button>
  );
};

/**
 * Hook for getting permission-based component state
 */
export function usePermissionState(permission?: string, action?: string, resource?: string) {
  const { user } = useAuth();

  if (!user) {
    return {
      hasAccess: false,
      disabled: true,
      visible: true,
      tooltip: 'Not authenticated'
    };
  }

  let hasAccess = true;

  if (permission && user.role) {
    hasAccess = PermissionMatrix.hasPermission(user.role, permission);
  } else if (action && resource && user.role) {
    hasAccess = RBACUtils.canPerformAction(user.role, action, resource);
  } else if ((permission || (action && resource)) && !user.role) {
    hasAccess = false;
  }

  return {
    hasAccess,
    disabled: !hasAccess,
    visible: true,
    tooltip: hasAccess ? undefined : 'Insufficient permissions'
  };
}

/**
 * Higher-order component for permission-based component wrapping
 */
export function withPermissions<T extends object>(
  Component: React.ComponentType<T>,
  permissionConfig: {
    permission?: string;
    action?: string;
    resource?: string;
    hideIfNoAccess?: boolean;
  }
) {
  return function PermissionWrappedComponent(props: T) {
    return (
      <PermissionWrapper {...permissionConfig}>
        <Component {...props} />
      </PermissionWrapper>
    );
  };
}

export default PermissionWrapper;
