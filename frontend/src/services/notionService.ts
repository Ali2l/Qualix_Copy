import api from './api';

export interface NotionConfigRequest {
  api_token: string;
}

export interface NotionConfigResponse {
  success: boolean;
  message: string;
  config?: {
    user_name?: string;
    user_id?: string;
    user_type?: string;
    avatar_url?: string;
    base_url?: string;
    notion_version?: string;
    enabled?: boolean;
    has_token?: boolean;
  };
}

export interface NotionSyncResponse {
  success: boolean;
  message: string;
  results?: {
    new_databases?: number;
    updated_databases?: number;
    total_databases?: number;
    new_pages?: number;
    updated_pages?: number;
    total_pages?: number;
    overall_status?: string;
    phases_completed?: string[];
    phases_failed?: string[];
    total_phases?: number;
    completed_count?: number;
    detailed_results?: any;
  };
}

export interface NotionComprehensiveSyncResults {
  overall_status: 'completed' | 'partial_success' | 'failed';
  phases_completed: string[];
  phases_failed: string[];
  total_phases: number;
  completed_count: number;
  detailed_results: {
    databases?: {
      new_databases?: number;
      updated_databases?: number;
      total_databases?: number;
      error?: string;
    };
    pages?: {
      new_pages?: number;
      updated_pages?: number;
      total_pages?: number;
      error?: string;
    };
  };
  sync_timestamp: string;
}

class NotionService {
  private readonly baseUrl = '/api/v1/notion';

  async testConnection(config: NotionConfigRequest): Promise<NotionConfigResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/config/test`, config);
      return response.data as NotionConfigResponse;
    } catch (error: any) {
      console.error('Error testing Notion connection:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to test Notion connection'
      };
    }
  }

  async saveConfig(config: NotionConfigRequest): Promise<NotionConfigResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/config/save`, config);
      return response.data as NotionConfigResponse;
    } catch (error: any) {
      console.error('Error saving Notion config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save Notion configuration'
      };
    }
  }

  async getConfig(): Promise<NotionConfigResponse> {
    try {
      const response = await api.get(`${this.baseUrl}/config`);
      return response.data as NotionConfigResponse;
    } catch (error: any) {
      console.error('Error getting Notion config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get Notion configuration'
      };
    }
  }

  async syncDatabases(): Promise<NotionSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/databases`);
      return response.data as NotionSyncResponse;
    } catch (error: any) {
      console.error('Error syncing Notion databases:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Notion databases'
      };
    }
  }

  async syncPages(): Promise<NotionSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/pages`);
      return response.data as NotionSyncResponse;
    } catch (error: any) {
      console.error('Error syncing Notion pages:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Notion pages'
      };
    }
  }

  async syncAll(): Promise<NotionSyncResponse> {
    try {
      const response = await api.post(`${this.baseUrl}/sync/all`);
      return response.data as NotionSyncResponse;
    } catch (error: any) {
      console.error('Error syncing all Notion data:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync all Notion data'
      };
    }
  }

  async disableIntegration(): Promise<NotionConfigResponse> {
    try {
      const response = await api.delete(`${this.baseUrl}/config`);
      return response.data as NotionConfigResponse;
    } catch (error: any) {
      console.error('Error disabling Notion integration:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to disable Notion integration'
      };
    }
  }
}

export const notionService = new NotionService();
export { NotionService };
