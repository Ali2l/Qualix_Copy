import { 
  signInWithEmailAndPassword, 
  createUserWithEmailAndPassword,
  User
} from 'firebase/auth';
import { auth } from '../firebase';

export interface DevUser {
  uid: string;
  email: string;
  role: 'viewer' | 'qa_engineer' | 'project_manager' | 'tenant_admin' | 'super_admin';
  tenantId: string;
}

// Development users for testing
export const DEV_USERS: DevUser[] = [
  {
    uid: 'dev-viewer-001',
    email: 'viewer@qualix.dev',
    role: 'viewer',
    tenantId: 'tenant-001'
  },
  {
    uid: 'dev-qa-001',
    email: 'qa@qualix.dev',
    role: 'qa_engineer',
    tenantId: 'tenant-001'
  },
  {
    uid: 'dev-pm-001',
    email: 'pm@qualix.dev',
    role: 'project_manager',
    tenantId: 'tenant-001'
  },
  {
    uid: 'dev-admin-001',
    email: 'admin@qualix.dev',
    role: 'tenant_admin',
    tenantId: 'tenant-001'
  },
  {
    uid: 'dev-super-001',
    email: 'super@qualix.dev',
    role: 'super_admin',
    tenantId: 'tenant-001'
  }
];

export class AuthService {
  /**
   * Create development users in Firebase emulator
   */
  static async createDevUsers(): Promise<void> {
    if (process.env.NODE_ENV !== 'development' || 
        process.env.REACT_APP_USE_FIREBASE_EMULATOR !== 'true') {
      return;
    }

    const password = 'dev123456'; // Simple password for development

    for (const devUser of DEV_USERS) {
      try {
        // Try to create the user
        await createUserWithEmailAndPassword(auth, devUser.email, password);
        console.log(`Created dev user: ${devUser.email} (${devUser.role})`);
      } catch (error: any) {
        // User might already exist, which is fine
        if (error.code !== 'auth/email-already-in-use') {
          console.warn(`Failed to create dev user ${devUser.email}:`, error.message);
        }
      }
    }
  }

  /**
   * Login with development credentials
   */
  static async loginAsDev(role: DevUser['role']): Promise<User | null> {
    if (process.env.NODE_ENV !== 'development') {
      throw new Error('Development login only available in development mode');
    }

    const devUser = DEV_USERS.find(user => user.role === role);
    if (!devUser) {
      throw new Error(`No development user found for role: ${role}`);
    }

    try {
      const userCredential = await signInWithEmailAndPassword(
        auth, 
        devUser.email, 
        'dev123456'
      );
      return userCredential.user;
    } catch (error) {
      console.error('Development login failed:', error);
      throw error;
    }
  }

  /**
   * Get development user by role
   */
  static getDevUser(role: DevUser['role']): DevUser | undefined {
    return DEV_USERS.find(user => user.role === role);
  }
}

// Initialize development users when the module loads
if (process.env.NODE_ENV === 'development' && 
    process.env.REACT_APP_USE_FIREBASE_EMULATOR === 'true') {
  // Wait a bit for Firebase to initialize, then create dev users
  setTimeout(() => {
    AuthService.createDevUsers().catch(console.error);
  }, 2000);
}