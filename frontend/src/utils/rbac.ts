/**
 * Role-Based Access Control (RBAC) utilities for frontend.
 */

import React from 'react';

export interface UserRole {
  role: 'viewer' | 'qa_engineer' | 'project_manager' | 'tenant_admin' | 'super_admin';
  tenant_id: string;
}

export interface Permission {
  action: string;
  resource: string;
}

/**
 * RBAC Permission Matrix - matches backend implementation
 */
export class PermissionMatrix {
  private static readonly ROLE_PERMISSIONS: Record<string, string[]> = {
    viewer: [
      'TESTCASE_READ',
      'USERSTORY_READ', 
      'PROJECT_READ',
      'DASHBOARD_VIEW'
    ],
    qa_engineer: [
      'TESTCASE_READ',
      'TESTCASE_CREATE',
      'TESTCASE_EDIT',
      'TESTCASE_DELETE',
      'TESTCASE_GENERATE',
      'TESTCASE_APPROVE',
      'TESTCASE_REJECT',
      'USERSTORY_READ',
      'PROJECT_READ',
      'DASHBOARD_VIEW'
    ],
    project_manager: [
      'TESTCASE_READ',
      'TESTCASE_CREATE',
      'TESTCASE_EDIT',
      'TESTCASE_DELETE',
      'TESTCASE_GENERATE',
      'TESTCASE_APPROVE',
      'TESTCASE_REJECT',
      'USERSTORY_READ',
      'USERSTORY_CREATE',
      'USERSTORY_EDIT',
      'USERSTORY_DELETE',
      'PROJECT_READ',
      'PROJECT_CREATE',
      'PROJECT_EDIT',
      'PROJECT_DELETE',
      'DASHBOARD_VIEW'
    ],
    tenant_admin: [
      'TESTCASE_READ',
      'TESTCASE_CREATE',
      'TESTCASE_EDIT',
      'TESTCASE_DELETE',
      'TESTCASE_GENERATE',
      'TESTCASE_APPROVE',
      'TESTCASE_REJECT',
      'USERSTORY_READ',
      'USERSTORY_CREATE',
      'USERSTORY_EDIT',
      'USERSTORY_DELETE',
      'PROJECT_READ',
      'PROJECT_CREATE',
      'PROJECT_EDIT',
      'PROJECT_DELETE',
      'USER_READ',
      'USER_CREATE',
      'USER_EDIT',
      'USER_DELETE',
      'USER_INVITE',
      'INTEGRATION_READ',
      'INTEGRATION_CREATE',
      'INTEGRATION_EDIT',
      'INTEGRATION_DELETE',
      'SETTINGS_READ',
      'SETTINGS_EDIT',
      'DASHBOARD_VIEW',
      'AUDIT_LOGS'
    ],
    super_admin: [
      'TESTCASE_READ',
      'TESTCASE_CREATE',
      'TESTCASE_EDIT',
      'TESTCASE_DELETE',
      'TESTCASE_GENERATE',
      'TESTCASE_APPROVE',
      'TESTCASE_REJECT',
      'USERSTORY_READ',
      'USERSTORY_CREATE',
      'USERSTORY_EDIT',
      'USERSTORY_DELETE',
      'PROJECT_READ',
      'PROJECT_CREATE',
      'PROJECT_EDIT',
      'PROJECT_DELETE',
      'USER_READ',
      'USER_CREATE',
      'USER_EDIT',
      'USER_DELETE',
      'USER_INVITE',
      'INTEGRATION_READ',
      'INTEGRATION_CREATE',
      'INTEGRATION_EDIT',
      'INTEGRATION_DELETE',
      'SETTINGS_READ',
      'SETTINGS_EDIT',
      'TENANT_READ',
      'TENANT_CREATE',
      'TENANT_EDIT',
      'TENANT_DELETE',
      'SYSTEM_BACKUP',
      'SYSTEM_RESTORE',
      'DASHBOARD_VIEW',
      'AUDIT_LOGS'
    ]
  };

  /**
   * Check if a role has a specific permission
   */
  static hasPermission(role: string, permission: string): boolean {
    const permissions = this.ROLE_PERMISSIONS[role] || [];
    return permissions.includes(permission);
  }

  /**
   * Get all permissions for a role
   */
  static getRolePermissions(role: string): string[] {
    return this.ROLE_PERMISSIONS[role] || [];
  }

  /**
   * Get user capabilities based on role
   */
  static getUserCapabilities(role: string) {
    return {
      // Test Case Management
      canViewTestCases: this.hasPermission(role, 'TESTCASE_READ'),
      canCreateTestCases: this.hasPermission(role, 'TESTCASE_CREATE'),
      canEditTestCases: this.hasPermission(role, 'TESTCASE_EDIT'),
      canDeleteTestCases: this.hasPermission(role, 'TESTCASE_DELETE'),
      canGenerateTestCases: this.hasPermission(role, 'TESTCASE_GENERATE'),
      canApproveTestCases: this.hasPermission(role, 'TESTCASE_APPROVE'),
      
      // User Story Management
      canViewUserStories: this.hasPermission(role, 'USERSTORY_READ'),
      canCreateUserStories: this.hasPermission(role, 'USERSTORY_CREATE'),
      canEditUserStories: this.hasPermission(role, 'USERSTORY_EDIT'),
      canDeleteUserStories: this.hasPermission(role, 'USERSTORY_DELETE'),
      
      // Project Management
      canViewProjects: this.hasPermission(role, 'PROJECT_READ'),
      canCreateProjects: this.hasPermission(role, 'PROJECT_CREATE'),
      canEditProjects: this.hasPermission(role, 'PROJECT_EDIT'),
      canDeleteProjects: this.hasPermission(role, 'PROJECT_DELETE'),
      
      // User Management
      canViewUsers: this.hasPermission(role, 'USER_READ'),
      canCreateUsers: this.hasPermission(role, 'USER_CREATE'),
      canEditUsers: this.hasPermission(role, 'USER_EDIT'),
      canDeleteUsers: this.hasPermission(role, 'USER_DELETE'),
      canInviteUsers: this.hasPermission(role, 'USER_INVITE'),
      
      // Integration Management
      canViewIntegrations: this.hasPermission(role, 'INTEGRATION_READ'),
      canManageIntegrations: this.hasPermission(role, 'INTEGRATION_CREATE'),
      
      // Settings Management
      canViewSettings: this.hasPermission(role, 'SETTINGS_READ'),
      canEditSettings: this.hasPermission(role, 'SETTINGS_EDIT'),
      
      // Tenant Management
      canViewTenants: this.hasPermission(role, 'TENANT_READ'),
      canManageTenants: this.hasPermission(role, 'TENANT_CREATE'),
      
      // System Operations
      canViewAuditLogs: this.hasPermission(role, 'AUDIT_LOGS'),
      canPerformBackup: this.hasPermission(role, 'SYSTEM_BACKUP'),
      
      // General Capabilities
      isReadOnly: role === 'viewer',
      isAdmin: ['tenant_admin', 'super_admin'].includes(role),
      isSuperAdmin: role === 'super_admin'
    };
  }
}

/**
 * Role hierarchy for minimum role checks
 */
export class RoleHierarchy {
  private static readonly ROLE_LEVELS = {
    viewer: 1,
    qa_engineer: 2,
    project_manager: 3,
    tenant_admin: 4,
    super_admin: 5
  };

  /**
   * Get numeric level for a role
   */
  static getRoleLevel(role: string): number {
    return this.ROLE_LEVELS[role as keyof typeof this.ROLE_LEVELS] || 0;
  }

  /**
   * Check if user has minimum role requirement
   */
  static hasMinimumRole(userRole: string, requiredRole: string): boolean {
    return this.getRoleLevel(userRole) >= this.getRoleLevel(requiredRole);
  }
}

/**
 * RBAC utility functions for components
 */
export class RBACUtils {
  /**
   * Check if current user can access a route
   */
  static canAccessRoute(userRole: string, routePath: string): boolean {
    const routePermissions: Record<string, string> = {
      '/dashboard': 'DASHBOARD_VIEW',
      '/test-cases': 'TESTCASE_READ',
      '/user-stories': 'USERSTORY_READ',
      '/projects': 'PROJECT_READ',
      '/users': 'USER_READ',
      '/integrations': 'INTEGRATION_READ',
      '/settings': 'SETTINGS_READ',
      '/admin': 'USER_READ',
      '/audit-logs': 'AUDIT_LOGS'
    };

    // Check for exact path match first
    const requiredPermission = routePermissions[routePath];
    if (requiredPermission) {
      return PermissionMatrix.hasPermission(userRole, requiredPermission);
    }

    // Check for partial path matches
    for (const [route, permission] of Object.entries(routePermissions)) {
      if (routePath.startsWith(route)) {
        return PermissionMatrix.hasPermission(userRole, permission);
      }
    }

    // Default to allowing access if no specific permission required
    return true;
  }

  /**
   * Get filtered navigation menu items based on user role
   */
  static getAccessibleMenuItems(userRole: string) {
    const capabilities = PermissionMatrix.getUserCapabilities(userRole);
    
    const menuItems = [
      {
        key: 'dashboard',
        path: '/dashboard',
        visible: capabilities.canViewTestCases // Everyone with read access can see dashboard
      },
      {
        key: 'test-cases',
        path: '/test-cases',
        visible: capabilities.canViewTestCases
      },
      {
        key: 'user-stories',
        path: '/user-stories',
        visible: capabilities.canViewUserStories
      },
      {
        key: 'projects',
        path: '/projects',
        visible: capabilities.canViewProjects
      },
      {
        key: 'users',
        path: '/users',
        visible: capabilities.canViewUsers
      },
      {
        key: 'integrations',
        path: '/integrations',
        visible: capabilities.canViewIntegrations
      },
      {
        key: 'settings',
        path: '/settings',
        visible: capabilities.canViewSettings
      },
      {
        key: 'audit-logs',
        path: '/audit-logs',
        visible: capabilities.canViewAuditLogs
      }
    ];

    return menuItems.filter(item => item.visible);
  }

  /**
   * Check if user can perform an action on a resource
   */
  static canPerformAction(userRole: string, action: string, resource: string): boolean {
    const permission = `${resource.toUpperCase()}_${action.toUpperCase()}`;
    return PermissionMatrix.hasPermission(userRole, permission);
  }

  /**
   * Get disabled state for UI actions based on permissions
   */
  static getActionState(userRole: string, resource: string, action: string) {
    const canPerform = this.canPerformAction(userRole, action, resource);
    return {
      disabled: !canPerform,
      visible: true, // For now, show all actions but disable them
      tooltip: canPerform ? undefined : 'Insufficient permissions'
    };
  }

  /**
   * Check tenant isolation (for cross-tenant access prevention)
   */
  static canAccessTenant(userRole: string, userTenantId: string, resourceTenantId: string): boolean {
    // Super admin can access any tenant
    if (userRole === 'super_admin') {
      return true;
    }
    
    // Regular users can only access their own tenant
    return userTenantId === resourceTenantId;
  }

  /**
   * Get role-specific dashboard widgets
   */
  static getDashboardWidgets(userRole: string) {
    const capabilities = PermissionMatrix.getUserCapabilities(userRole);
    
    const widgets = [
      {
        key: 'test-cases-overview',
        visible: capabilities.canViewTestCases
      },
      {
        key: 'project-stats',
        visible: capabilities.canViewProjects
      },
      {
        key: 'user-management',
        visible: capabilities.canViewUsers
      },
      {
        key: 'system-health',
        visible: capabilities.isAdmin
      },
      {
        key: 'audit-summary',
        visible: capabilities.canViewAuditLogs
      }
    ];

    return widgets.filter(widget => widget.visible);
  }

  /**
   * Validate if user can access a specific resource
   */
  static validateResourceAccess(
    userRole: string,
    userTenantId: string,
    resourceTenantId: string,
    requiredPermission?: string
  ): { allowed: boolean; reason?: string } {
    // Check tenant isolation first
    if (!this.canAccessTenant(userRole, userTenantId, resourceTenantId)) {
      return {
        allowed: false,
        reason: 'Cross-tenant access denied'
      };
    }

    // Check specific permission if provided
    if (requiredPermission && !PermissionMatrix.hasPermission(userRole, requiredPermission)) {
      return {
        allowed: false,
        reason: `Insufficient permissions: ${requiredPermission} required`
      };
    }

    return { allowed: true };
  }
}

/**
 * Higher-order component for role-based rendering
 */
export function withRoleCheck<T extends object>(
  Component: React.ComponentType<T>,
  requiredPermission: string
): React.ComponentType<T> {
  return function RoleProtectedComponent(props: T) {
    // This would integrate with your auth context
    // For now, returning a placeholder
    return React.createElement(Component, props);
  };
}

/**
 * Hook for checking permissions in functional components
 */
export function usePermissions(userRole?: string) {
  if (!userRole) {
    return {
      hasPermission: () => false,
      capabilities: {},
      canAccessRoute: () => false
    };
  }

  return {
    hasPermission: (permission: string) => PermissionMatrix.hasPermission(userRole, permission),
    capabilities: PermissionMatrix.getUserCapabilities(userRole),
    canAccessRoute: (routePath: string) => RBACUtils.canAccessRoute(userRole, routePath),
    canPerformAction: (action: string, resource: string) => 
      RBACUtils.canPerformAction(userRole, action, resource)
  };
}

export default RBACUtils;
