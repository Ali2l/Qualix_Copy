/**
 * JIRA Integration Service for Qualix Frontend
 * Handles JIRA configuration and synchronization operations
 */
import { apiClient } from './api';

export interface JIRAConfig {
  base_url: string;
  email: string;
  api_token?: string;
  enabled?: boolean;
  has_token?: boolean;
}

export interface JIRAConfigRequest {
  base_url: string;
  email: string;
  api_token: string;
}

export interface JIRAConfigResponse {
  success: boolean;
  message: string;
  config?: {
    user_email?: string;
    user_name?: string;
    account_id?: string;
    base_url?: string;
    email?: string;
    enabled?: boolean;
    has_token?: boolean;
  };
}

export interface JIRASyncResults {
  total_fetched?: number;
  new_projects?: number;
  updated_projects?: number;
  new_boards?: number;
  updated_boards?: number;
  new_sprints?: number;
  updated_sprints?: number;
  new_versions?: number;
  updated_versions?: number;
  new_issues?: number;
  updated_issues?: number;
  epics?: { new: number; updated: number };
  tasks?: { new: number; updated: number };
  raw_all_issues?: { new: number; updated: number };
  errors?: string[];
}

export interface JIRAComprehensiveSyncResults {
  sync_started: string;
  sync_completed?: string;
  phases_completed: string[];
  phases_failed: string[];
  overall_status: 'in_progress' | 'completed' | 'partial_success' | 'failed';
  results: {
    projects?: JIRASyncResults;
    boards?: JIRASyncResults;
    sprints?: JIRASyncResults;
    versions?: JIRASyncResults;
    issues?: JIRASyncResults;
  };
}

export interface JIRASyncResponse {
  success: boolean;
  message: string;
  results?: JIRASyncResults | JIRAComprehensiveSyncResults | {
    projects?: JIRASyncResults;
    issues?: JIRASyncResults;
  };
}

class JIRAService {
  private baseURL = '/api/v1/jira';

  /**
   * Test JIRA connection with provided credentials
   */
  async testConnection(config: JIRAConfigRequest): Promise<JIRAConfigResponse> {
    try {
      const response = await apiClient.post<JIRAConfigResponse>(
        `${this.baseURL}/config/test`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error testing JIRA connection:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to test JIRA connection'
      };
    }
  }

  /**
   * Save JIRA configuration after successful test
   */
  async saveConfig(config: JIRAConfigRequest): Promise<JIRAConfigResponse> {
    try {
      const response = await apiClient.post<JIRAConfigResponse>(
        `${this.baseURL}/config/save`,
        config
      );
      return response.data;
    } catch (error: any) {
      console.error('Error saving JIRA config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to save JIRA configuration'
      };
    }
  }

  /**
   * Get current JIRA configuration status
   */
  async getConfig(): Promise<JIRAConfigResponse> {
    try {
      const response = await apiClient.get<JIRAConfigResponse>(`${this.baseURL}/config`);
      return response.data;
    } catch (error: any) {
      console.error('Error getting JIRA config:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to get JIRA configuration'
      };
    }
  }

  /**
   * Sync JIRA projects to database
   */
  async syncProjects(): Promise<JIRASyncResponse> {
    try {
      const response = await apiClient.post<JIRASyncResponse>(`${this.baseURL}/sync/projects`);
      return response.data;
    } catch (error: any) {
      console.error('Error syncing projects:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync JIRA projects'
      };
    }
  }

  /**
   * Sync JIRA issues to database
   */
  async syncIssues(projectKey?: string): Promise<JIRASyncResponse> {
    try {
      const params = projectKey ? { project_key: projectKey } : {};
      const response = await apiClient.post<JIRASyncResponse>(
        `${this.baseURL}/sync/issues`,
        {},
        { params }
      );
      return response.data;
    } catch (error: any) {
      console.error('Error syncing issues:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to sync JIRA issues'
      };
    }
  }

  /**
   * Perform full sync (projects + issues)
   */
  async syncAll(): Promise<JIRASyncResponse> {
    try {
      const response = await apiClient.post<JIRASyncResponse>(`${this.baseURL}/sync/all`);
      return response.data;
    } catch (error: any) {
      console.error('Error performing full sync:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to perform full JIRA sync'
      };
    }
  }

  /**
   * Disable JIRA integration
   */
  async disableIntegration(): Promise<JIRAConfigResponse> {
    try {
      const response = await apiClient.delete<JIRAConfigResponse>(`${this.baseURL}/config`);
      return response.data;
    } catch (error: any) {
      console.error('Error disabling JIRA integration:', error);
      return {
        success: false,
        message: error.response?.data?.message || 'Failed to disable JIRA integration'
      };
    }
  }

  /**
   * Check if JIRA is configured and enabled
   */
  async isConfigured(): Promise<boolean> {
    try {
      const response = await this.getConfig();
      return response.success && response.config?.enabled === true;
    } catch (error) {
      console.error('Error checking JIRA configuration:', error);
      return false;
    }
  }

  /**
   * Trigger auto-sync if JIRA is configured
   * Used by pages that need to load project/issue data
   */
  async autoSyncIfConfigured(): Promise<{ 
    synced: boolean; 
    results?: JIRASyncResponse;
    error?: string;
  }> {
    try {
      const isConfigured = await this.isConfigured();
      
      if (!isConfigured) {
        return { synced: false };
      }

      console.log('JIRA configured, triggering auto-sync...');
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

export const jiraService = new JIRAService();
export default jiraService;
