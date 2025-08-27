import api from './api';

export interface GitHubConfigRequest {
  base_url: string;
  token: string;
}

export interface GitHubConfigResponse {
  success: boolean;
  message: string;
  config?: {
    user_name?: string;
    user_email?: string;
    user_id?: string;
    login?: string;
    base_url?: string;
    enabled?: boolean;
    has_token?: boolean;
    last_sync?: string;
    created_at?: string;
    updated_at?: string;
  };
}

export interface GitHubSyncResponse {
  success: boolean;
  message: string;
  results?: {
    new_repositories?: number;
    updated_repositories?: number;
    total_repositories?: number;
    new_issues?: number;
    updated_issues?: number;
    total_issues?: number;
    total_pull_requests?: number;
    total_members?: number;
    overall_status?: string;
    phases_completed?: string[];
    phases_failed?: string[];
    total_phases?: number;
    completed_count?: number;
    detailed_results?: any;
    sync_timestamp?: string;
  };
}

export interface GitHubComprehensiveSyncResults {
  overall_status: 'completed' | 'partial_success' | 'failed';
  phases_completed: string[];
  phases_failed: string[];
  total_phases: number;
  completed_count: number;
  detailed_results: {
    repositories?: {
      total_repositories?: number;
      error?: string;
    };
    issues?: {
      total_issues?: number;
      error?: string;
    };
    pull_requests?: {
      total_pull_requests?: number;
      error?: string;
    };
    members?: {
      total_members?: number;
      error?: string;
    };
  };
  sync_timestamp: string;
}

class GitHubService {
  private readonly baseUrl = '/api/v1/github';

  async testConnection(config: GitHubConfigRequest): Promise<GitHubConfigResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/config/test`, config);
      return response.data as GitHubConfigResponse;
    } catch (error: any) {
      console.error('Error testing GitHub connection:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to test GitHub connection'
      };
    }
  }

  async saveConfig(config: GitHubConfigRequest): Promise<GitHubConfigResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/config/save`, config);
      return response.data as GitHubConfigResponse;
    } catch (error: any) {
      console.error('Error saving GitHub config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save GitHub configuration'
      };
    }
  }

  async getConfig(): Promise<GitHubConfigResponse> {
    try {
      const response = await api.get(`${this.baseUrl}/config`);
      return response.data as GitHubConfigResponse;
    } catch (error: any) {
      console.error('Error getting GitHub config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get GitHub configuration'
      };
    }
  }

  async syncRepositories(): Promise<GitHubSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/repositories`);
      return response.data as GitHubSyncResponse;
    } catch (error: any) {
      console.error('Error syncing GitHub repositories:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync GitHub repositories'
      };
    }
  }

  async syncIssues(): Promise<GitHubSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/issues`);
      return response.data as GitHubSyncResponse;
    } catch (error: any) {
      console.error('Error syncing GitHub issues:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync GitHub issues'
      };
    }
  }

  async syncAll(): Promise<GitHubSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/all`);
      return response.data as GitHubSyncResponse;
    } catch (error: any) {
      console.error('Error syncing all GitHub data:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync all GitHub data'
      };
    }
  }

  async disableIntegration(): Promise<GitHubConfigResponse> {
    try {
      const response = await api.delete(`${this.baseUrl}/config`);
      return response.data as GitHubConfigResponse;
    } catch (error: any) {
      console.error('Error disabling GitHub integration:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to disable GitHub integration'
      };
    }
  }
}

export const githubService = new GitHubService();
export { GitHubService };
