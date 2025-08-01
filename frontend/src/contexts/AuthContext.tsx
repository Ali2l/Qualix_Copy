import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import {
  User,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
  IdTokenResult
} from 'firebase/auth';
import { doc, getDoc } from 'firebase/firestore';
import { auth, db } from '../firebase';

// User roles based on the product requirements
export type UserRole = 'super_admin' | 'tenant_admin' | 'project_manager' | 'qa_engineer' | 'viewer' | 'pending';

// User profile from Firestore
export interface UserProfile {
  uid: string;
  email: string;
  displayName: string;
  role: UserRole | 'pending';
  status: 'pending' | 'approved' | 'rejected';
  createdAt: string;
  approvedAt: string | null;
  approvedBy: string | null;
}

// Extended user interface with custom claims and profile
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
  status?: 'pending' | 'approved' | 'rejected';
  getIdToken: (forceRefresh?: boolean) => Promise<string>;
  getIdTokenResult: (forceRefresh?: boolean) => Promise<IdTokenResult>;
}

// Authentication context interface
interface AuthContextType {
  currentUser: AuthUser | null;
  user: AuthUser | null; // Alias for currentUser
  role: UserRole | 'pending' | undefined;
  status: 'pending' | 'approved' | 'rejected' | undefined;
  displayName: string | undefined;
  tenant_id: string | undefined;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (role: UserRole) => boolean;
  hasAnyRole: (roles: UserRole[]) => boolean;
  hasMinimumRole: (minimumRole: UserRole) => boolean;
  canAccess: (allowedRoles: UserRole[]) => boolean;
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

  // Login function with approval check
  const login = async (email: string, password: string): Promise<void> => {
    try {
      const userCredential = await signInWithEmailAndPassword(auth, email, password);
      const user = userCredential.user;

      // Check user profile in Firestore
      const userDoc = await getDoc(doc(db, 'users', user.uid));

      if (!userDoc.exists()) {
        // User doesn't have a profile, sign them out
        await signOut(auth);
        throw new Error('User profile not found. Please contact administrator.');
      }

      const userProfile = userDoc.data() as UserProfile;

      // Check if user is approved
      if (userProfile.status !== 'approved') {
        await signOut(auth);

        if (userProfile.status === 'pending') {
          throw new Error('Your account is awaiting approval. Please contact administrator.');
        } else if (userProfile.status === 'rejected') {
          throw new Error('Your account has been rejected. Please contact administrator.');
        }
      }

      // User is approved, login will proceed through onAuthStateChanged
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

  // Extract user profile and custom claims
  const extractUserProfile = async (user: User): Promise<AuthUser> => {
    try {
      // Get custom claims from token
      const tokenResult: IdTokenResult = await user.getIdTokenResult();
      const customClaims = tokenResult.claims;

      // Get user profile from Firestore
      const userDoc = await getDoc(doc(db, 'users', user.uid));
      let userProfile: UserProfile | undefined;

      if (userDoc.exists()) {
        userProfile = userDoc.data() as UserProfile;

        // Check if user is approved
        if (userProfile.status !== 'approved') {
          // Sign out unapproved users
          await signOut(auth);
          throw new Error('Your account is awaiting approval.');
        }
      }

      // Store token in localStorage for API calls
      const token = await user.getIdToken();
      localStorage.setItem('firebase_token', token);

      return {
        uid: user.uid,
        email: user.email,
        displayName: userProfile?.displayName || user.displayName,
        photoURL: user.photoURL,
        emailVerified: user.emailVerified,
        role: (userProfile?.role as UserRole) || (customClaims.role as UserRole),
        status: userProfile?.status,
        tenantId: customClaims.tenant_id as string,
        customClaims,
        profile: userProfile,
        getIdToken: user.getIdToken.bind(user),
        getIdTokenResult: user.getIdTokenResult.bind(user)
      };
    } catch (error) {
      console.error('Error extracting user profile:', error);

      // If it's an approval error, re-throw it
      if (error instanceof Error && error.message.includes('approval')) {
        throw error;
      }

      return {
        uid: user.uid,
        email: user.email,
        displayName: user.displayName,
        photoURL: user.photoURL,
        emailVerified: user.emailVerified,
        role: undefined,
        status: undefined,
        tenantId: undefined,
        customClaims: {},
        profile: undefined,
        getIdToken: user.getIdToken.bind(user),
        getIdTokenResult: user.getIdTokenResult.bind(user)
      };
    }
  };

  // Set up authentication state listener
  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      try {
        if (user) {
          const authUser = await extractUserProfile(user);
          setCurrentUser(authUser);
        } else {
          setCurrentUser(null);
        }
      } catch (error) {
        console.error('Auth state change error:', error);
        setCurrentUser(null);
        // Don't show error message here as it will be handled by login
      }
      setLoading(false);
    });

    return unsubscribe;
  }, []);

  // Context value
  const value: AuthContextType = {
    currentUser,
    user: currentUser, // Alias for currentUser
    role: currentUser?.role,
    status: currentUser?.status,
    displayName: currentUser?.displayName || undefined,
    tenant_id: currentUser?.tenantId || undefined,
    loading,
    login,
    register,
    logout,
    hasRole,
    hasAnyRole,
    hasMinimumRole,
    canAccess
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
};