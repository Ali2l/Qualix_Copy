import { apiClient } from './api';

// User interfaces
export interface UserProfile {
  uid: string;
  email: string;
  displayName: string;
  role: string;
  status: 'pending' | 'approved' | 'active' | 'rejected' | 'suspended';
  createdAt: string;
  approvedAt: string | null;
  approvedBy: string | null;
  updatedAt?: string;
}

export interface PendingUsersResponse {
  data: UserProfile[];
  total: number;
  message: string;
}

export interface ApproveUserRequest {
  role?: string;
}

export interface UpdateUserStatusRequest {
  status: 'approved' | 'rejected';
  role?: string;
}

// Users service
export const usersService = {
  // Get all pending users (super admin only)
  async getPendingUsers(): Promise<PendingUsersResponse> {
    try {
      const response = await apiClient.get<PendingUsersResponse>('/api/v1/users/pending');
      return response.data;
    } catch (error) {
      console.error('Error fetching pending users:', error);
      throw error;
    }
  },

  // Get all users (super admin only)
  async getAllUsers(): Promise<PendingUsersResponse> {
    try {
      const response = await apiClient.get<PendingUsersResponse>('/api/v1/users/');
      return response.data;
    } catch (error) {
      console.error('Error fetching all users:', error);
      throw error;
    }
  },

  // Get user profile by UID
  async getUserProfile(uid: string): Promise<UserProfile> {
    try {
      const response = await apiClient.get<{ data: UserProfile }>(`/api/v1/users/profile/${uid}`);
      return response.data.data;
    } catch (error) {
      console.error('Error fetching user profile:', error);
      throw error;
    }
  },

  // Approve user with role assignment
  async approveUser(uid: string, role: string = 'qa_engineer'): Promise<UserProfile> {
    try {
      const response = await apiClient.post<{ data: UserProfile }>(`/api/v1/users/${uid}/approve`, {
        role
      });
      return response.data.data;
    } catch (error) {
      console.error('Error approving user:', error);
      throw error;
    }
  },

  // Reject user
  async rejectUser(uid: string): Promise<UserProfile> {
    try {
      const response = await apiClient.put<{ data: UserProfile }>(`/api/v1/users/${uid}/status`, {
        status: 'rejected'
      });
      return response.data.data;
    } catch (error) {
      console.error('Error rejecting user:', error);
      throw error;
    }
  },

  // Update user status
  async updateUserStatus(uid: string, status: 'approved' | 'rejected', role?: string): Promise<UserProfile> {
    try {
      const response = await apiClient.put<{ data: UserProfile }>(`/api/v1/users/${uid}/status`, {
        status,
        role
      });
      return response.data.data;
    } catch (error) {
      console.error('Error updating user status:', error);
      throw error;
    }
  },

  // Set user role in Firebase Auth (super admin only)
  async setUserRole(uid: string, role: string): Promise<void> {
    try {
      await apiClient.post('/api/v1/auth/set-role', {
        uid,
        role
      });
    } catch (error) {
      console.error('Error setting user role:', error);
      throw error;
    }
  },

  // Verify user claims (super admin only)
  async verifyUserClaims(uid: string): Promise<any> {
    try {
      const response = await apiClient.get(`/api/v1/auth/verify-claims/${uid}`);
      return response.data;
    } catch (error) {
      console.error('Error verifying user claims:', error);
      throw error;
    }
  }
};