import { useAuth, UserRole } from '../contexts/AuthContext';

/**
 * Custom hook to check user role and approval status
 * Returns functions to check roles and approval status
 */
export const useAuthRole = () => {
  const { 
    currentUser, 
    hasRole, 
    hasAnyRole, 
    hasMinimumRole,
    canAccess,
    isApproved 
  } = useAuth();

  /**
   * Check if the user is authenticated, approved, and has the specified role
   * @param role Role to check
   * @returns Boolean indicating if user has role and is approved
   */
  const hasRoleAndApproved = (role: UserRole): boolean => {
    return !!currentUser && isApproved() && hasRole(role);
  };

  /**
   * Check if the user is authenticated, approved, and has any of the specified roles
   * @param roles Array of roles to check
   * @returns Boolean indicating if user has any of the roles and is approved
   */
  const hasAnyRoleAndApproved = (roles: UserRole[]): boolean => {
    return !!currentUser && isApproved() && hasAnyRole(roles);
  };

  /**
   * Check if the user is authenticated, approved, and has at least the minimum role
   * @param minimumRole Minimum role level required
   * @returns Boolean indicating if user has minimum role and is approved
   */
  const hasMinimumRoleAndApproved = (minimumRole: UserRole): boolean => {
    return !!currentUser && isApproved() && hasMinimumRole(minimumRole);
  };

  /**
   * Check if the user is authenticated, approved, and can access based on allowed roles
   * @param allowedRoles Array of allowed roles
   * @returns Boolean indicating if user can access and is approved
   */
  const canAccessAndApproved = (allowedRoles: UserRole[]): boolean => {
    return !!currentUser && isApproved() && canAccess(allowedRoles);
  };

  return {
    hasRoleAndApproved,
    hasAnyRoleAndApproved,
    hasMinimumRoleAndApproved,
    canAccessAndApproved,
    isAuthenticated: !!currentUser,
    isUserApproved: isApproved(),
    currentUser
  };
};

export default useAuthRole;
