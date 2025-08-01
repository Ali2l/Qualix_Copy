import { useAuth, UserRole } from '../contexts/AuthContext';

/**
 * Custom hook for role-based access control in UI components
 */
export const useRoleAccess = () => {
  const { currentUser, role, hasRole, hasAnyRole, hasMinimumRole, canAccess } = useAuth();

  /**
   * Check if user can access a specific page/feature
   */
  const canAccessPage = (allowedRoles: UserRole[]): boolean => {
    return canAccess(allowedRoles);
  };

  /**
   * Check if user can perform a specific action
   */
  const canPerformAction = (requiredRoles: UserRole[]): boolean => {
    return canAccess(requiredRoles);
  };

  /**
   * Check if user can see a specific UI element
   */
  const canSeeElement = (allowedRoles: UserRole[]): boolean => {
    return canAccess(allowedRoles);
  };

  /**
   * Get user's permission level for conditional rendering
   */
  const getPermissionLevel = (): number => {
    const roleHierarchy: Record<UserRole, number> = {
      'pending': -1,
      'viewer': 0,
      'qa_engineer': 1,
      'project_manager': 2,
      'tenant_admin': 3,
      'super_admin': 4
    };
    return role ? roleHierarchy[role] : -1;
  };

  /**
   * Check if user is admin (tenant_admin or super_admin)
   */
  const isAdmin = (): boolean => {
    return hasAnyRole(['tenant_admin', 'super_admin']);
  };

  /**
   * Check if user is super admin
   */
  const isSuperAdmin = (): boolean => {
    return hasRole('super_admin');
  };

  /**
   * Check if user can manage projects
   */
  const canManageProjects = (): boolean => {
    return hasMinimumRole('project_manager');
  };

  /**
   * Check if user can generate test cases
   */
  const canGenerateTestCases = (): boolean => {
    return hasMinimumRole('qa_engineer');
  };

  /**
   * Check if user can approve test cases
   */
  const canApproveTestCases = (): boolean => {
    return hasMinimumRole('project_manager');
  };

  /**
   * Check if user can delete resources
   */
  const canDeleteResources = (): boolean => {
    return hasAnyRole(['tenant_admin', 'super_admin']);
  };

  /**
   * Check if user can manage requests
   */
  const canManageRequests = (): boolean => {
    return hasRole('super_admin');
  };

  /**
   * Check if user can view analytics/dashboard
   */
  const canViewDashboard = (): boolean => {
    return currentUser !== null; // All authenticated users can view dashboard
  };

  return {
    // Basic checks
    currentUser,
    role,
    hasRole,
    hasAnyRole,
    hasMinimumRole,
    canAccess,
    
    // Page access
    canAccessPage,
    
    // Action permissions
    canPerformAction,
    canSeeElement,
    
    // Utility functions
    getPermissionLevel,
    isAdmin,
    isSuperAdmin,
    
    // Feature-specific permissions
    canManageProjects,
    canGenerateTestCases,
    canApproveTestCases,
    canDeleteResources,
    canManageRequests,
    canViewDashboard
  };
};

export default useRoleAccess;