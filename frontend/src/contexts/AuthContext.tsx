import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import {
  User,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
  onIdTokenChanged,
  IdTokenResult
} from 'firebase/auth';
import { auth } from '../firebase';

// User roles based on the product requirements
export type UserRole = 'super_admin' | 'tenant_admin' | 'project_manager' | 'qa_engineer' | 'viewer' | 'pending';

// User profile from custom claims (no Firestore dependency)
export interface UserProfile {
  uid: string;
  email: string;
  displayName: string;
  role: UserRole;
  status: 'pending' | 'approved' | 'active' | 'rejected' | 'suspended';
  createdAt: string;
  approvedAt: string | null;
  approvedBy: string | null;
}

// Extended user interface with custom claims
export interface AuthUser {
  uid: string;
  email: string | null;
  displayName: string | null;
  photoURL: string | null;
  emailVerified: boolean;
  role?: UserRole;
  tenantId?: string | null;
  customClaims?: Record<string, any>;
  profile?: UserProfile;
  status?: 'pending' | 'approved' | 'active' | 'rejected' | 'suspended';
  mustChangePassword?: boolean;
  getIdToken: (forceRefresh?: boolean) => Promise<string>;
  getIdTokenResult: (forceRefresh?: boolean) => Promise<IdTokenResult>;
}

// Authentication context interface
interface AuthContextType {
  currentUser: AuthUser | null;
  user: AuthUser | null; // Alias for currentUser
  role: UserRole | undefined;
  status: 'pending' | 'approved' | 'active' | 'rejected' | 'suspended' | undefined;
  displayName: string | undefined;
  tenant_id: string | undefined;
  mustChangePassword?: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (role: UserRole) => boolean;
  hasAnyRole: (roles: UserRole[]) => boolean;
  hasMinimumRole: (minimumRole: UserRole) => boolean;
  canAccess: (allowedRoles: UserRole[]) => boolean;
  isApproved: () => boolean;
}

// Create the authentication context
const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Custom hook to use the auth context
export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Authentication provider props
interface AuthProviderProps {
  children: ReactNode;
}

// Authentication provider component
export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [currentUser, setCurrentUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  // Login function using only Firebase Auth custom claims
  const login = async (email: string, password: string): Promise<void> => {
    try {
      const userCredential = await signInWithEmailAndPassword(auth, email, password);
      const user = userCredential.user;

      // Get custom claims to verify user has proper role and approval status
      const tokenResult = await user.getIdTokenResult(true);
      const customClaims = tokenResult.claims;
      
      console.log('User claims after login:', customClaims);
      
      // Extract role, approval status, and tenant_id from custom claims
      const role = customClaims.role as UserRole;
      const approved = customClaims.approved as boolean;
      const tenantId = customClaims.tenant_id as string;
      
      // If not approved, allow login but will redirect in the UI
      if (!approved) {
        console.log('User not approved, will be redirected to /access-pending');
        // We don't sign out here, instead we'll handle this with a redirect in the UI
      }
      
      // If we get here, the user is authenticated and we have their claims
      console.log('Login successful with custom claims:', {
        role,
        approved,
        tenantId
      });
      
      // Store the claims in localStorage for easy access
      localStorage.setItem('user_role', role || 'pending');
      localStorage.setItem('user_approved', String(approved || false));
      localStorage.setItem('user_tenant_id', tenantId || '');
      
      // User authentication will proceed through onAuthStateChanged
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  };

  // Register function
  const register = async (email: string, password: string): Promise<void> => {
    try {
      await createUserWithEmailAndPassword(auth, email, password);
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  };

  // Logout function
  const logout = async (): Promise<void> => {
    try {
      await signOut(auth);
      // Clear token from localStorage on logout
      localStorage.removeItem('firebase_token');
    } catch (error) {
      console.error('Logout error:', error);
      throw error;
    }
  };

  // Check if user has specific role
  const hasRole = (role: UserRole): boolean => {
    return currentUser?.role === role;
  };

  // Check if user has any of the specified roles
  const hasAnyRole = (roles: UserRole[]): boolean => {
    return currentUser?.role ? roles.includes(currentUser.role) : false;
  };

  // Role hierarchy for minimum role checks
  const roleHierarchy: Record<UserRole, number> = {
    'pending': -1,
    'viewer': 0,
    'qa_engineer': 1,
    'project_manager': 2,
    'tenant_admin': 3,
    'super_admin': 4
  };

  // Check if user has minimum role level
  const hasMinimumRole = (minimumRole: UserRole): boolean => {
    if (!currentUser?.role) return false;
    const userLevel = roleHierarchy[currentUser.role];
    const requiredLevel = roleHierarchy[minimumRole];
    return userLevel >= requiredLevel;
  };

  // Check if user can access based on allowed roles
  const canAccess = (allowedRoles: UserRole[]): boolean => {
    return hasAnyRole(allowedRoles);
  };

  // Extract user profile from custom claims only (no Firestore)
  const extractUserProfile = async (user: User): Promise<AuthUser> => {
    try {
      // Get custom claims from ID token (force refresh to pick up new claims)
      const tokenResult = await user.getIdTokenResult(true);
      const customClaims = tokenResult.claims;
      
      console.log('Raw custom claims:', customClaims);
      
      // Extract role, approval status, and tenant_id
      const role = (customClaims.role as UserRole) || 'pending';
      const approved = customClaims.approved as boolean || false;
      const tenantId = customClaims.tenant_id as string || null;
      const mustChangePassword = Boolean((customClaims as any).require_password_change);
      
      // Set status based on approved flag
      let userStatus: 'approved' | 'pending' | 'rejected' = approved ? 'approved' : 'pending';
      
      console.log('User status from claims:', { role, approved, tenantId, userStatus });
      
      // Always allow superadmin and tenant_admin roles to login regardless of status
      // This ensures existing admin accounts continue to work
      const isAdmin = role === 'super_admin' || role === 'tenant_admin';
      
      // For admin users, always treat as approved
      if (isAdmin) {
        console.log('Admin user detected - allowing access regardless of approval status');
        userStatus = 'approved';
      }

      // Create user profile from custom claims
      const userProfile: UserProfile = {
        uid: user.uid,
        email: user.email || '',
        displayName: user.displayName || user.email?.split('@')[0] || 'User',
        role: customClaims.role as UserRole,
        status: userStatus || 'approved',
        createdAt: (customClaims.createdAt as string) || new Date().toISOString(),
        approvedAt: (customClaims.approvedAt as string) || null,
        approvedBy: (customClaims.approvedBy as string) || null
      };

      // Store token in localStorage for API calls
      const token = await user.getIdToken();
      localStorage.setItem('firebase_token', token);

      console.log('User profile extracted from custom claims:', {
        email: user.email,
        role: customClaims.role,
        status: userStatus,
        tenant_id: customClaims.tenant_id,
        require_password_change: mustChangePassword
      });

      return {
        uid: user.uid,
        email: user.email,
        displayName: userProfile.displayName,
        photoURL: user.photoURL,
        emailVerified: user.emailVerified,
        role: userProfile.role,
        status: userProfile.status,
        tenantId: customClaims.tenant_id as string,
        customClaims,
        profile: userProfile,
        mustChangePassword,
        getIdToken: user.getIdToken.bind(user),
        getIdTokenResult: user.getIdTokenResult.bind(user)
      };
    } catch (error) {
      console.error('Error extracting user profile:', error);
      throw error;
    }
  };

  // Set up authentication state listener
  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      try {
        if (user) {
          const authUser = await extractUserProfile(user);
          setCurrentUser(authUser);
          console.log('User authenticated successfully:', authUser.email, authUser.role);
        } else {
          setCurrentUser(null);
          console.log('User signed out');
        }
      } catch (error) {
        console.error('Auth state change error:', error);
        setCurrentUser(null);
        // Sign out user if there's an error with their profile
        if (user) {
          await signOut(auth);
        }
      }
      setLoading(false);
    });

    return unsubscribe;
  }, []);

  // Listen for ID token changes to refresh claims in context (e.g., after password change)
  useEffect(() => {
    const unsubscribe = onIdTokenChanged(auth, async (user) => {
      if (!user) return;
      try {
        const authUser = await extractUserProfile(user);
        setCurrentUser(authUser);
      } catch (e) {
        console.error('onIdTokenChanged error:', e);
      }
    });
    return unsubscribe;
  }, []);

  // Check if the current user is approved
  const isApproved = (): boolean => {
    // User is approved if status is 'active' or 'approved'
    return currentUser?.status === 'active' || currentUser?.status === 'approved';
  };

  // Context value
  const value: AuthContextType = {
    currentUser,
    user: currentUser, // Alias for currentUser
    role: currentUser?.role,
    status: currentUser?.status,
    displayName: currentUser?.displayName || undefined,
    tenant_id: currentUser?.tenantId || undefined,
    mustChangePassword: currentUser?.mustChangePassword,
    loading,
    login,
    register,
    logout,
    hasRole,
    hasAnyRole,
    hasMinimumRole,
    canAccess,
    isApproved
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
};