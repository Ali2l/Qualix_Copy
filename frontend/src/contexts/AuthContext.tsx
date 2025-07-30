import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import {
  User,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
  IdTokenResult
} from 'firebase/auth';
import { auth } from '../firebase';

// User roles based on the product requirements
export type UserRole = 'super_admin' | 'tenant_admin' | 'project_manager' | 'qa_engineer' | 'viewer';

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
  getIdToken: (forceRefresh?: boolean) => Promise<string>;
  getIdTokenResult: (forceRefresh?: boolean) => Promise<IdTokenResult>;
}

// Authentication context interface
interface AuthContextType {
  currentUser: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (role: UserRole) => boolean;
  hasAnyRole: (roles: UserRole[]) => boolean;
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

  // Login function
  const login = async (email: string, password: string): Promise<void> => {
    try {
      await signInWithEmailAndPassword(auth, email, password);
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

  // Extract custom claims from ID token
  const extractCustomClaims = async (user: User): Promise<AuthUser> => {
    try {
      const tokenResult: IdTokenResult = await user.getIdTokenResult();
      const customClaims = tokenResult.claims;

      // Store token in localStorage for API calls
      const token = await user.getIdToken();
      localStorage.setItem('firebase_token', token);

      return {
        uid: user.uid,
        email: user.email,
        displayName: user.displayName,
        photoURL: user.photoURL,
        emailVerified: user.emailVerified,
        role: customClaims.role as UserRole,
        tenantId: customClaims.tenant_id as string,
        customClaims,
        getIdToken: user.getIdToken.bind(user),
        getIdTokenResult: user.getIdTokenResult.bind(user)
      };
    } catch (error) {
      console.error('Error extracting custom claims:', error);
      return {
        uid: user.uid,
        email: user.email,
        displayName: user.displayName,
        photoURL: user.photoURL,
        emailVerified: user.emailVerified,
        role: undefined,
        tenantId: undefined,
        customClaims: {},
        getIdToken: user.getIdToken.bind(user),
        getIdTokenResult: user.getIdTokenResult.bind(user)
      };
    }
  };

  // Set up authentication state listener
  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      if (user) {
        const authUser = await extractCustomClaims(user);
        setCurrentUser(authUser);
      } else {
        setCurrentUser(null);
      }
      setLoading(false);
    });

    return unsubscribe;
  }, []);

  // Context value
  const value: AuthContextType = {
    currentUser,
    loading,
    login,
    register,
    logout,
    hasRole,
    hasAnyRole
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
};