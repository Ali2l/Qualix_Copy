import api from './api';

export interface AzureDevOpsConfigRequest {
  organization: string;
  token: string;
}

export interface AzureDevOpsConfigResponse {
  success: boolean;
  message: string;
  config?: {
    user_name?: string;
    user_email?: string;
    user_id?: string;
    organization?: string;
    enabled?: boolean;
    has_token?: boolean;
    last_sync?: string;
    created_at?: string;
    updated_at?: string;
  };
}

export interface AzureDevOpsSyncResponse {
  success: boolean;
  message: string;
  results?: {
    new_projects?: number;
    updated_projects?: number;
    total_projects?: number;
    new_work_items?: number;
    updated_work_items?: number;
    total_work_items?: number;
    total_repositories?: number;
    total_builds?: number;
    overall_status?: string;
    phases_completed?: string[];
    phases_failed?: string[];
    total_phases?: number;
    completed_count?: number;
    detailed_results?: any;
    sync_timestamp?: string;
  };
}

export interface AzureDevOpsComprehensiveSyncResults {
  overall_status: 'completed' | 'partial_success' | 'failed';
  phases_completed: string[];
  phases_failed: string[];
  total_phases: number;
  completed_count: number;
  detailed_results: {
    projects?: {
      total_projects?: number;
      error?: string;
    };
    work_items?: {
      total_work_items?: number;
      error?: string;
    };
    repositories?: {
      total_repositories?: number;
      error?: string;
    };
    builds?: {
      total_builds?: number;
      error?: string;
    };
  };
  sync_timestamp: string;
}

class AzureDevOpsService {
  private readonly baseUrl = '/api/v1/azure-devops';

  async testConnection(config: AzureDevOpsConfigRequest): Promise<AzureDevOpsConfigResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/config/test`, config);
      return response.data as AzureDevOpsConfigResponse;
    } catch (error: any) {
      console.error('Error testing Azure DevOps connection:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to test Azure DevOps connection'
      };
    }
  }

  async saveConfig(config: AzureDevOpsConfigRequest): Promise<AzureDevOpsConfigResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/config/save`, config);
      return response.data as AzureDevOpsConfigResponse;
    } catch (error: any) {
      console.error('Error saving Azure DevOps config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save Azure DevOps configuration'
      };
    }
  }

  async getConfig(): Promise<AzureDevOpsConfigResponse> {
    try {
      const response = await api.get(`${this.baseUrl}/config`);
      return response.data as AzureDevOpsConfigResponse;
    } catch (error: any) {
      console.error('Error getting Azure DevOps config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get Azure DevOps configuration'
      };
    }
  }

  async syncProjects(): Promise<AzureDevOpsSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/projects`);
      return response.data as AzureDevOpsSyncResponse;
    } catch (error: any) {
      console.error('Error syncing Azure DevOps projects:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Azure DevOps projects'
      };
    }
  }

  async syncWorkItems(): Promise<AzureDevOpsSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/work-items`);
      return response.data as AzureDevOpsSyncResponse;
    } catch (error: any) {
      console.error('Error syncing Azure DevOps work items:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Azure DevOps work items'
      };
    }
  }

  async syncAll(): Promise<AzureDevOpsSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/all`);
      return response.data as AzureDevOpsSyncResponse;
    } catch (error: any) {
      console.error('Error syncing all Azure DevOps data:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync all Azure DevOps data'
      };
    }
  }

  async disableIntegration(): Promise<AzureDevOpsConfigResponse> {
    try {
      const response = await api.delete(`${this.baseUrl}/config`);
      return response.data as AzureDevOpsConfigResponse;
    } catch (error: any) {
      console.error('Error disabling Azure DevOps integration:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to disable Azure DevOps integration'
      };
    }
  }
}

export const azureDevOpsService = new AzureDevOpsService();
export { AzureDevOpsService };
