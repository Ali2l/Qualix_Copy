import { apiClient } from './api';

export interface UserPermissions {
  uid: string;
  email: string;
  name: string;
  role: string;
  permissions: Record<string, boolean>;
  overrides: Record<string, boolean>;
  last_updated?: string;
  updated_by?: string;
}

export interface PermissionMetadata {
  permissions: string[];
  descriptions: Record<string, string>;
  categories: Record<string, string[]>;
  roles: Record<string, Record<string, boolean>>;
}

export interface BulkUpdateRequest {
  user_uids: string[];
  permission: string;
  value: boolean;
}

export interface BulkUpdateResponse {
  success: boolean;
  message: string;
  updated_count: number;
  failed_users: string[];
}

export interface PermissionUpdateRequest {
  permission: string;
  value: boolean;
}

export interface RoleChangeRequest {
  new_role: string;
  clear_overrides?: boolean;
}

export class PermissionsApiService {
  /**
   * Get resolved permissions for a specific user
   */
  async getUserPermissions(uid: string): Promise<UserPermissions> {
    const response = await apiClient.get(`/api/v1/users/${uid}/permissions`);
    return response.data as UserPermissions;
  }

  /**
   * Update a specific permission for a user
   */
  async updateUserPermission(uid: string, permission: string, value: boolean): Promise<any> {
    const response = await apiClient.put(
      `/api/v1/users/${uid}/permissions/${permission}`,
      { permission, value }
    );
    return response.data;
  }

  /**
   * Reset user permissions to role defaults (remove all overrides)
   */
  async resetUserPermissions(uid: string): Promise<any> {
    const response = await apiClient.delete(`/api/v1/users/${uid}/permissions/overrides`);
    return response.data;
  }

  /**
   * Update user role and optionally clear permission overrides
   */
  async updateUserRole(uid: string, newRole: string, clearOverrides: boolean = true): Promise<any> {
    const response = await apiClient.put(
      `/api/v1/users/${uid}/role`,
      { new_role: newRole, clear_overrides: clearOverrides }
    );
    return response.data;
  }

  /**
   * Bulk update a permission for multiple users
   */
  async bulkUpdatePermission(request: BulkUpdateRequest): Promise<BulkUpdateResponse> {
    const response = await apiClient.post('/api/v1/users/permissions/bulk-update', request);
    return response.data as BulkUpdateResponse;
  }

  /**
   * Get permission metadata (available permissions, descriptions, role defaults)
   */
  async getPermissionMetadata(): Promise<PermissionMetadata> {
    const response = await apiClient.get('/api/v1/permissions/metadata');
    return response.data as PermissionMetadata;
  }

  /**
   * Get all users who have permission overrides
   */
  async getUsersWithOverrides(limit: number = 100): Promise<any> {
    const response = await apiClient.get(`/api/v1/users/permissions/overrides?limit=${limit}`);
    return response.data;
  }

  /**
   * Get all users with enhanced permission info
   */
  async getAllUsersWithPermissions(): Promise<any> {
    const response = await apiClient.get('/api/v1/users/');
    return response.data;
  }
}

// Export singleton instance
export const permissionsApi = new PermissionsApiService();
