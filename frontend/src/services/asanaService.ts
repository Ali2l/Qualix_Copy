/**
 * Asana Integration Service for Qualix Frontend
 * Handles Asana configuration and synchronization operations
 */
import { apiClient } from './api';

export interface AsanaConfig {
  base_url: string;
  api_token?: string;
  enabled?: boolean;
  has_token?: boolean;
}

export interface AsanaConfigRequest {
  base_url: string;
  api_token: string;
}

export interface AsanaConfigResponse {
  success: boolean;
  message: string;
  config?: {
    user_email?: string;
    user_name?: string;
    user_gid?: string;
    photo?: string;
    base_url?: string;
    enabled?: boolean;
    has_token?: boolean;
  };
}

export interface AsanaSyncResults {
  new_workspaces?: number;
  updated_workspaces?: number;
  new_projects?: number;
  updated_projects?: number;
  new_tasks?: number;
  updated_tasks?: number;
  new_teams?: number;
  updated_teams?: number;
  errors?: string[];
}

export interface AsanaComprehensiveSyncResults {
  sync_started: string;
  sync_completed?: string;
  phases_completed: string[];
  phases_failed: string[];
  overall_status: 'in_progress' | 'completed' | 'partial_success' | 'failed';
  results: {
    workspaces?: AsanaSyncResults;
    projects?: AsanaSyncResults;
    tasks?: AsanaSyncResults;
    teams?: AsanaSyncResults;
  };
}

export interface AsanaSyncResponse {
  success: boolean;
  message: string;
  results?: AsanaSyncResults | AsanaComprehensiveSyncResults | {
    workspaces?: AsanaSyncResults;
    projects?: AsanaSyncResults;
    tasks?: AsanaSyncResults;
    teams?: AsanaSyncResults;
  };
}

class AsanaService {
  private baseURL = '/api/v1/asana';

  /**
   * Test Asana connection with provided credentials
   */
  async testConnection(config: AsanaConfigRequest): Promise<AsanaConfigResponse> {
    try {
      const response = await apiClient.post<AsanaConfigResponse>(
        `${this.baseURL}/config/test`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error testing Asana connection:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to test Asana connection'
      };
    }
  }

  /**
   * Save Asana configuration after successful test
   */
  async saveConfig(config: AsanaConfigRequest): Promise<AsanaConfigResponse> {
    try {
      const response = await apiClient.post<AsanaConfigResponse>(
        `${this.baseURL}/config/save`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error saving Asana config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save Asana configuration'
      };
    }
  }

  /**
   * Get current Asana configuration status
   */
  async getConfig(): Promise<AsanaConfigResponse> {
    try {
      const response = await apiClient.get<AsanaConfigResponse>(`${this.baseURL}/config`);
      return response.data;
    } catch (error: any) {
      console.error('Error getting Asana config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get Asana configuration'
      };
    }
  }

  /**
   * Sync Asana workspaces to database
   */
  async syncWorkspaces(): Promise<AsanaSyncResponse> {
    try {
      const response = await apiClient.post<AsanaSyncResponse>(`${this.baseURL}/sync/workspaces`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing workspaces:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Asana workspaces'
      };
    }
  }

  /**
   * Sync Asana projects to database
   */
  async syncProjects(): Promise<AsanaSyncResponse> {
    try {
      const response = await apiClient.post<AsanaSyncResponse>(`${this.baseURL}/sync/projects`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing projects:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Asana projects'
      };
    }
  }

  /**
   * Sync Asana tasks to database
   */
  async syncTasks(): Promise<AsanaSyncResponse> {
    try {
      const response = await apiClient.post<AsanaSyncResponse>(`${this.baseURL}/sync/tasks`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing tasks:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Asana tasks'
      };
    }
  }

  /**
   * Sync Asana teams to database
   */
  async syncTeams(): Promise<AsanaSyncResponse> {
    try {
      const response = await apiClient.post<AsanaSyncResponse>(`${this.baseURL}/sync/teams`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing teams:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync Asana teams'
      };
    }
  }

  /**
   * Perform full sync (workspaces + projects + tasks + teams)
   */
  async syncAll(): Promise<AsanaSyncResponse> {
    try {
      const response = await apiClient.post<AsanaSyncResponse>(`${this.baseURL}/sync/all`);
      return response.data;
    } catch (error: any) {
      console.error('Error performing full sync:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to perform full Asana sync'
      };
    }
  }

  /**
   * Disable Asana integration
   */
  async disableIntegration(): Promise<AsanaConfigResponse> {
    try {
      const response = await apiClient.delete<AsanaConfigResponse>(`${this.baseURL}/config`);
      return response.data;
    } catch (error: any) {
      console.error('Error disabling Asana integration:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to disable Asana integration'
      };
    }
  }

  /**
   * Check if Asana is configured and enabled
   */
  async isConfigured(): Promise<boolean> {
    try {
      const response = await this.getConfig();
      return response.success && response.config?.enabled === true;
    } catch (error) {
      console.error('Error checking Asana configuration:', error);
      return false;
    }
  }

  /**
   * Trigger auto-sync if Asana is configured
   * Used by pages that need to load project/task data
   */
  async autoSyncIfConfigured(): Promise<{ 
    synced: boolean; 
    results?: AsanaSyncResponse;
    error?: string;
  }> {
    try {
      const isConfigured = await this.isConfigured();
      
      if (!isConfigured) {
        return { synced: false };
      }

      console.log('Asana configured, triggering auto-sync...');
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

export const asanaService = new AsanaService();
export default asanaService;
