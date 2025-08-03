import { apiClient } from './api';

// Type definitions
export interface UserProfile {
  uid: string;
  email: string;
  displayName: string;
  role: string;
  status: string;
  createdAt: string;
  approvedAt: string | null;
  approvedBy: string | null;
  requestedRole?: string;
  rejectedAt?: string | null;
  rejectedBy?: string | null;
}

export interface CreateUserRequest {
  uid: string;
  email: string;
  displayName: string;
  role?: string;
  status?: string;
}

export interface UpdateUserStatusRequest {
  status: 'approved' | 'rejected';
  role?: string;
}

export interface UserResponse {
  data: UserProfile;
  message: string;
}

export interface UsersListResponse {
  data: UserProfile[];
  total: number;
  message: string;
}

// User service for interacting with user management APIs
export const userService = {
  // Create a new user profile in MongoDB
  async createUserProfile(userData: CreateUserRequest): Promise<UserResponse> {
    try {
      console.log('Making API request to create user profile:', userData);
      const response = await apiClient.post<UserResponse>('/api/v1/users/profile', userData);
      console.log('API response for create user profile:', response);
      return response.data;
    } catch (error: any) {
      console.error('Error creating user profile:', error);
      throw error;
    }
  },

  // Get user profile by UID
  async getUserProfile(uid: string): Promise<UserResponse> {
    try {
      const response = await apiClient.get<UserResponse>(`/api/v1/users/profile/${uid}`);
      return response.data;
    } catch (error: any) {
      console.error('Error getting user profile:', error);
      throw error;
    }
  },

  // List all pending users (requires super_admin role)
  async getPendingUsers(): Promise<UsersListResponse> {
    try {
      console.log('Making API request to get pending users');
      const response = await apiClient.get<UsersListResponse>('/api/v1/requests/pending');
      console.log('API response for pending users:', response);
      // Check if the response is valid and has the expected structure
      if (!response.data || !Array.isArray(response.data.data)) {
        console.warn('Unexpected API response structure:', response);
        // Return an empty list as fallback
        return { data: [], total: 0, message: 'No pending users found' };
      }
      return response.data;
    } catch (error: any) {
      console.error('Error getting pending users:', error);
      // Return empty result on error instead of throwing to prevent UI crashes
      return { data: [], total: 0, message: 'Error retrieving users' };
    }
  },
  
  // List all approved users (requires super_admin role)
  async getApprovedUsers(): Promise<UsersListResponse> {
    try {
      console.log('Making API request to get approved users');
      // Currently, we don't have a dedicated endpoint for approved users
      // In a production environment, we would need a proper backend endpoint for this
      // For now, returning an empty response as this method isn't being used directly
      return { 
        data: [], 
        total: 0, 
        message: 'No approved users found - needs backend endpoint' 
      };
    } catch (error: any) {
      console.error('Error getting approved users:', error);
      return { data: [], total: 0, message: 'Error retrieving users' };
    }
  },
  
  // List all rejected users (requires super_admin role)
  async getRejectedUsers(): Promise<UsersListResponse> {
    try {
      console.log('Making API request to get rejected users');
      // Currently, we don't have a dedicated endpoint for rejected users
      // In a production environment, we would need a proper backend endpoint for this
      // For now, returning an empty response as this method isn't being used directly
      return { 
        data: [], 
        total: 0, 
        message: 'No rejected users found - needs backend endpoint' 
      };
    } catch (error: any) {
      console.error('Error getting rejected users:', error);
      return { data: [], total: 0, message: 'Error retrieving users' };
    }
  },
  
  // List all users with access requests (pending, approved, rejected)
  async getAllAccessRequests(): Promise<UsersListResponse> {
    try {
      console.log('Making API request to get all access requests');
      // Use the new /requests/all endpoint that returns all users with their statuses
      const response = await apiClient.get<UsersListResponse>('/api/v1/requests/all');
      console.log('API response for all access requests:', response);
      
      if (!response.data || !Array.isArray(response.data.data)) {
        console.warn('Unexpected API response structure:', response);
        return { data: [], total: 0, message: 'No users found' };
      }
      
      return response.data;
    } catch (error: any) {
      console.error('Error getting all access requests:', error);
      return { data: [], total: 0, message: 'Error retrieving users' };
    }
  },

  // List all users (requires super_admin role)
  async getAllUsers(): Promise<UsersListResponse> {
    try {
      const response = await apiClient.get<UsersListResponse>('/api/v1/users');
      return response.data;
    } catch (error: any) {
      console.error('Error getting all users:', error);
      throw error;
    }
  },

  // Approve a user with a specific role (requires super_admin role)
  async approveUser(uid: string, role: string): Promise<UserResponse> {
    try {
      console.log(`Approving user ${uid} with role ${role}`);
      const response = await apiClient.post<UserResponse>(`/api/v1/requests/${uid}/approve`, {
        role,
        tenant_id: "" // Using empty string as default tenant_id (backend requires string, not null)
      });
      return response.data;
    } catch (error: any) {
      console.error('Error approving user:', error);
      throw error;
    }
  },

  // Reject a user (requires super_admin role)
  async rejectUser(uid: string): Promise<UserResponse> {
    try {
      console.log(`Rejecting user ${uid}`);
      const response = await apiClient.post<UserResponse>(`/api/v1/requests/${uid}/reject`, {});
      return response.data;
    } catch (error: any) {
      console.error('Error rejecting user:', error);
      throw error;
    }
  },

  // Delete a user profile (requires super_admin role)
  async deleteUserProfile(uid: string): Promise<{ message: string }> {
    try {
      const response = await apiClient.delete<{ message: string }>(`/api/v1/users/${uid}`);
      return response.data;
    } catch (error: any) {
      console.error('Error deleting user profile:', error);
      throw error;
    }
  }
};
