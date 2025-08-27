/**
 * GitLab Integration Service for Qualix Frontend
 * Handles GitLab configuration and synchronization operations
 */
import { apiClient } from './api';

export interface GitLabConfig {
  base_url: string;
  api_token?: string;
  enabled?: boolean;
  has_token?: boolean;
}

export interface GitLabConfigRequest {
  base_url: string;
  api_token: string;
}

export interface GitLabConfigResponse {
  success: boolean;
  message: string;
  config?: {
    user_email?: string;
    user_name?: string;
    username?: string;
    user_id?: string;
    base_url?: string;
    enabled?: boolean;
    has_token?: boolean;
  };
}

export interface GitLabSyncResults {
  new_projects?: number;
  updated_projects?: number;
  new_issues?: number;
  updated_issues?: number;
  new_merge_requests?: number;
  updated_merge_requests?: number;
  errors?: string[];
}

export interface GitLabComprehensiveSyncResults {
  sync_started: string;
  sync_completed?: string;
  phases_completed: string[];
  phases_failed: string[];
  overall_status: 'in_progress' | 'completed' | 'partial_success' | 'failed';
  results: {
    projects?: GitLabSyncResults;
    issues?: GitLabSyncResults;
    merge_requests?: GitLabSyncResults;
  };
}

export interface GitLabSyncResponse {
  success: boolean;
  message: string;
  results?: GitLabSyncResults | GitLabComprehensiveSyncResults | {
    projects?: GitLabSyncResults;
    issues?: GitLabSyncResults;
    merge_requests?: GitLabSyncResults;
  };
}

class GitLabService {
  private baseURL = '/api/v1/gitlab';

  /**
   * Test GitLab connection with provided credentials
   */
  async testConnection(config: GitLabConfigRequest): Promise<GitLabConfigResponse> {
    try {
      const response = await apiClient.post<GitLabConfigResponse>(
        `${this.baseURL}/config/test`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error testing GitLab connection:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to test GitLab connection'
      };
    }
  }

  /**
   * Save GitLab configuration after successful test
   */
  async saveConfig(config: GitLabConfigRequest): Promise<GitLabConfigResponse> {
    try {
      const response = await apiClient.post<GitLabConfigResponse>(
        `${this.baseURL}/config/save`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error saving GitLab config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save GitLab configuration'
      };
    }
  }

  /**
   * Get current GitLab configuration status
   */
  async getConfig(): Promise<GitLabConfigResponse> {
    try {
      const response = await apiClient.get<GitLabConfigResponse>(`${this.baseURL}/config`);
      return response.data;
    } catch (error: any) {
      console.error('Error getting GitLab config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get GitLab configuration'
      };
    }
  }

  /**
   * Sync GitLab projects to database
   */
  async syncProjects(): Promise<GitLabSyncResponse> {
    try {
      const response = await apiClient.post<GitLabSyncResponse>(`${this.baseURL}/sync/projects`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing projects:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync GitLab projects'
      };
    }
  }

  /**
   * Sync GitLab issues to database
   */
  async syncIssues(): Promise<GitLabSyncResponse> {
    try {
      const response = await apiClient.post<GitLabSyncResponse>(`${this.baseURL}/sync/issues`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing issues:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync GitLab issues'
      };
    }
  }

  /**
   * Sync GitLab merge requests to database
   */
  async syncMergeRequests(): Promise<GitLabSyncResponse> {
    try {
      const response = await apiClient.post<GitLabSyncResponse>(`${this.baseURL}/sync/merge-requests`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing merge requests:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync GitLab merge requests'
      };
    }
  }

  /**
   * Perform full sync (projects + issues + merge requests)
   */
  async syncAll(): Promise<GitLabSyncResponse> {
    try {
      const response = await apiClient.post<GitLabSyncResponse>(`${this.baseURL}/sync/all`);
      return response.data;
    } catch (error: any) {
      console.error('Error performing full sync:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to perform full GitLab sync'
      };
    }
  }

  /**
   * Disable GitLab integration
   */
  async disableIntegration(): Promise<GitLabConfigResponse> {
    try {
      const response = await apiClient.delete<GitLabConfigResponse>(`${this.baseURL}/config`);
      return response.data;
    } catch (error: any) {
      console.error('Error disabling GitLab integration:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to disable GitLab integration'
      };
    }
  }

  /**
   * Check if GitLab is configured and enabled
   */
  async isConfigured(): Promise<boolean> {
    try {
      const response = await this.getConfig();
      return response.success && response.config?.enabled === true;
    } catch (error) {
      console.error('Error checking GitLab configuration:', error);
      return false;
    }
  }

  /**
   * Trigger auto-sync if GitLab is configured
   * Used by pages that need to load project/issue data
   */
  async autoSyncIfConfigured(): Promise<{ 
    synced: boolean; 
    results?: GitLabSyncResponse;
    error?: string;
  }> {
    try {
      const isConfigured = await this.isConfigured();
      
      if (!isConfigured) {
        return { synced: false };
      }

      console.log('GitLab configured, triggering auto-sync...');
      const results = await this.syncAll();
      
      return { 
        synced: true, 
        results,
        error: results.success ? undefined : results.message
      };
    } catch (error: any) {
      console.error('Error in auto-sync:', error);
      return { 
        synced: false, 
        error: error.message || 'Auto-sync failed'
      };
    }
  }
}

export const gitlabService = new GitLabService();
export default gitlabService;
