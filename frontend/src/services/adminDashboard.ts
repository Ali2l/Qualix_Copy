import { apiClient } from './api';

// Admin Dashboard interfaces with new metrics
export interface AdminDashboardStats {
  totalTenants: number;
  totalProjects: number;
  totalUserStories: number;
  generatedTestCases: number;
  testCaseValidationRate: number;
  aiGenerationJobs: number;
  projectSummaries: number;
  summaryApprovalRate: number;
}

export interface TestCaseStatusData {
  name: string;
  valid: number;
  invalid: number;
}

export interface ApprovalData {
  name: string;
  value: number;
  color: string;
}

export interface TimeSeriesData {
  date: string;
  testCases: number;
}

export interface Tenant {
  id: string;
  name: string;
  slug: string;
  status: string;
  db_name: string;
}

// Admin Dashboard service for super admin cross-tenant analytics
export const adminDashboardService = {
  // Get all tenants for dropdown selection
  async getTenants(): Promise<Tenant[]> {
    try {
      const response = await apiClient.get<{ tenants: Tenant[] }>('/api/v1/admin/dashboard/tenants');
      return response.data.tenants;
    } catch (error) {
      console.error('Error fetching tenants:', error);
      return [];
    }
  },

  // Get comprehensive admin dashboard metrics
  async getMetrics(
    tenantSlug?: string, 
    projectId?: string, 
    releaseId?: string
  ): Promise<{
    stats: AdminDashboardStats;
    charts: {
      testCaseStatus: TestCaseStatusData[];
      approvalRate: ApprovalData[];
      timeSeries: TimeSeriesData[];
    };
  }> {
    try {
      const params = new URLSearchParams();
      
      // Add tenant filter if specified
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      
      // Add project filter if specified and not 'all'
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      
      // Add release filter if specified and not 'all'
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      const response = await apiClient.get<{
        stats: AdminDashboardStats;
        charts: {
          testCaseStatus: TestCaseStatusData[];
          approvalRate: ApprovalData[];
          timeSeries: TimeSeriesData[];
        };
      }>(`/api/v1/admin/dashboard/metrics?${params.toString()}`);
      
      return response.data;
    } catch (error) {
      console.error('Error fetching admin dashboard metrics:', error);
      return {
        stats: {
          totalTenants: 0,
          totalProjects: 0,
          totalUserStories: 0,
          generatedTestCases: 0,
          testCaseValidationRate: 0,
          aiGenerationJobs: 0,
          projectSummaries: 0,
          summaryApprovalRate: 0
        },
        charts: {
          testCaseStatus: [],
          approvalRate: [
            { name: 'Approved', value: 0, color: '#52c41a' },
            { name: 'Unapproved', value: 100, color: '#ff4d4f' }
          ],
          timeSeries: []
        }
      };
    }
  },

  // Get admin dashboard statistics only
  async getStats(
    tenantSlug?: string, 
    projectId?: string, 
    releaseId?: string
  ): Promise<AdminDashboardStats> {
    try {
      const params = new URLSearchParams();
      
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      const response = await apiClient.get<{ stats: AdminDashboardStats }>(
        `/api/v1/admin/dashboard/stats?${params.toString()}`
      );
      
      return response.data.stats;
    } catch (error) {
      console.error('Error fetching admin dashboard stats:', error);
      return {
        totalTenants: 0,
        totalProjects: 0,
        totalUserStories: 0,
        generatedTestCases: 0,
        testCaseValidationRate: 0,
        aiGenerationJobs: 0,
        projectSummaries: 0,
        summaryApprovalRate: 0
      };
    }
  },

  // Get specific chart data
  async getChartData(
    chartType: 'testCaseStatus' | 'approvalRate' | 'timeSeries',
    tenantSlug?: string,
    projectId?: string, 
    releaseId?: string,
    days: number = 14
  ): Promise<TestCaseStatusData[] | ApprovalData[] | TimeSeriesData[]> {
    try {
      const params = new URLSearchParams();
      
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      if (chartType === 'timeSeries') {
        params.append('days', days.toString());
      }

      const response = await apiClient.get<{ data: any[] }>(
        `/api/v1/admin/dashboard/charts/${chartType}?${params.toString()}`
      );
      
      return response.data.data;
    } catch (error) {
      console.error(`Error fetching ${chartType} chart data:`, error);
      
      // Return appropriate empty/default data based on chart type
      if (chartType === 'approvalRate') {
        return [
          { name: 'Approved', value: 0, color: '#52c41a' },
          { name: 'Unapproved', value: 100, color: '#ff4d4f' }
        ];
      }
      
      return [];
    }
  },

  // Get projects for filtering (placeholder for future implementation)
  async getProjects(tenantSlug?: string): Promise<Array<{id: string, name: string}>> {
    try {
      const params = new URLSearchParams();
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }

      const response = await apiClient.get<{ projects: Array<{id: string, name: string}> }>(
        `/api/v1/admin/dashboard/projects?${params.toString()}`
      );
      
      return response.data.projects;
    } catch (error) {
      console.error('Error fetching admin dashboard projects:', error);
      return [{ id: 'all', name: 'All Projects' }];
    }
  },

  // Get releases for filtering (placeholder for future implementation)
  async getReleases(tenantSlug?: string, projectId?: string): Promise<Array<{id: string, name: string}>> {
    try {
      const params = new URLSearchParams();
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ releases: Array<{id: string, name: string}> }>(
        `/api/v1/admin/dashboard/releases?${params.toString()}`
      );
      
      return response.data.releases;
    } catch (error) {
      console.error('Error fetching admin dashboard releases:', error);
      return [{ id: 'all', name: 'All Releases' }];
    }
  },

  // Get AI model usage chart data
  async getAIModelUsage(tenantSlug?: string, projectId?: string): Promise<Array<{name: string, jobs: number}>> {
    try {
      const params = new URLSearchParams();
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ data: Array<{name: string, jobs: number}> }>(
        `/api/v1/admin/dashboard/charts/ai-model-usage?${params.toString()}`
      );
      
      return response.data.data;
    } catch (error) {
      console.error('Error fetching AI model usage:', error);
      return [];
    }
  },

  // Get tenant activity comparison chart data
  async getTenantActivity(projectId?: string): Promise<Array<{tenant: string, projects: number, stories: number, testCases: number, jobs: number}>> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ data: Array<{tenant: string, projects: number, stories: number, testCases: number, jobs: number}> }>(
        `/api/v1/admin/dashboard/charts/tenant-activity?${params.toString()}`
      );
      
      return response.data.data;
    } catch (error) {
      console.error('Error fetching tenant activity:', error);
      return [];
    }
  },

  // Get AI success rate chart data
  async getAISuccessRate(tenantSlug?: string, projectId?: string): Promise<Array<{name: string, value: number, color: string}>> {
    try {
      const params = new URLSearchParams();
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ data: Array<{name: string, value: number, color: string}> }>(
        `/api/v1/admin/dashboard/charts/ai-success-rate?${params.toString()}`
      );
      
      return response.data.data;
    } catch (error) {
      console.error('Error fetching AI success rate:', error);
      return [
        { name: 'Completed', value: 0, color: '#52c41a' },
        { name: 'Failed', value: 0, color: '#ff4d4f' }
      ];
    }
  },

  // Get project summaries status chart data
  async getProjectSummariesStatus(tenantSlug?: string, projectId?: string): Promise<Array<{status: string, count: number, color: string}>> {
    try {
      const params = new URLSearchParams();
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ data: Array<{status: string, count: number, color: string}> }>(
        `/api/v1/admin/dashboard/charts/project-summaries-status?${params.toString()}`
      );
      
      return response.data.data;
    } catch (error) {
      console.error('Error fetching project summaries status:', error);
      return [];
    }
  },

  // Get test case validation chart data
  async getTestCaseValidation(tenantSlug?: string, projectId?: string): Promise<Array<{name: string, value: number, color: string}>> {
    try {
      const params = new URLSearchParams();
      if (tenantSlug) {
        params.append('tenant_slug', tenantSlug);
      }
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ data: Array<{name: string, value: number, color: string}> }>(
        `/api/v1/admin/dashboard/charts/test-case-validation?${params.toString()}`
      );
      
      return response.data.data;
    } catch (error) {
      console.error('Error fetching test case validation:', error);
      return [
        { name: 'Valid', value: 0, color: '#52c41a' },
        { name: 'Not Validated', value: 100, color: '#faad14' },
        { name: 'Invalid', value: 0, color: '#ff4d4f' }
      ];
    }
  }
};
