import { apiClient } from './api';

// Dashboard interfaces
export interface DashboardStats {
  totalProjects: number;
  rawUserStories: number;
  cleanedUserStories: number;
  generatedTestCases: number;
  validTestCases: number;
  invalidTestCases: number;
  sprintMappings: number;
  approvalRate: number;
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

// Dashboard service using backend API
export const dashboardService = {
  // Get comprehensive dashboard metrics
  async getMetrics(projectId?: string, releaseId?: string, options?: { tenantSlug?: string }): Promise<{
    stats: DashboardStats;
    charts: {
      testCaseStatus: TestCaseStatusData[];
      approvalRate: ApprovalData[];
      timeSeries: TimeSeriesData[];
    };
  }> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      if (releaseId && releaseId !== 'all') {
        params.append('release', releaseId);
      }

      const response = await apiClient.get<{
        stats: DashboardStats;
        charts: {
          testCaseStatus: TestCaseStatusData[];
          approvalRate: ApprovalData[];
          timeSeries: TimeSeriesData[];
        };
      }>(`/api/v1/dashboard/metrics?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching dashboard metrics:', error);
      return {
        stats: {
          totalProjects: 0,
          rawUserStories: 0,
          cleanedUserStories: 0,
          generatedTestCases: 0,
          validTestCases: 0,
          invalidTestCases: 0,
          sprintMappings: 0,
          approvalRate: 0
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

  // Get dashboard statistics
  async getStats(projectId?: string, releaseId?: string, options?: { tenantSlug?: string }): Promise<DashboardStats> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      const response = await apiClient.get<DashboardStats>(
        `/api/v1/dashboard/stats?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching dashboard stats:', error);
      return {
        totalProjects: 0,
        rawUserStories: 0,
        cleanedUserStories: 0,
        generatedTestCases: 0,
        validTestCases: 0,
        invalidTestCases: 0,
        sprintMappings: 0,
        approvalRate: 0
      };
    }
  },

  // Get test case status data for bar chart
  async getTestCaseStatusData(projectId?: string, releaseId?: string, options?: { tenantSlug?: string }): Promise<TestCaseStatusData[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      const response = await apiClient.get<TestCaseStatusData[]>(
        `/api/v1/dashboard/charts/test-case-status?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching test case status data:', error);
      return [];
    }
  },

  // Get approval rate data for pie chart
  async getApprovalData(projectId?: string, releaseId?: string, options?: { tenantSlug?: string }): Promise<ApprovalData[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      const response = await apiClient.get<ApprovalData[]>(
        `/api/v1/dashboard/charts/approval-rate?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching approval data:', error);
      return [
        { name: 'Approved', value: 0, color: '#52c41a' },
        { name: 'Unapproved', value: 100, color: '#ff4d4f' }
      ];
    }
  },

  // Get time series data for line chart
  async getTimeSeriesData(days: number = 14, projectId?: string, releaseId?: string, options?: { tenantSlug?: string }): Promise<TimeSeriesData[]> {
    try {
      const params = new URLSearchParams();
      params.append('days', days.toString());
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }
      if (releaseId && releaseId !== 'all') {
        params.append('release_id', releaseId);
      }

      const response = await apiClient.get<TimeSeriesData[]>(
        `/api/v1/dashboard/charts/time-series?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching time series data:', error);
      return [];
    }
  },

  // Get available releases for filtering
  async getAvailableReleases(projectId?: string, options?: { tenantSlug?: string }): Promise<string[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get<{ releases: string[] }>(
        `/api/v1/dashboard/releases?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.releases;
    } catch (error) {
      console.error('Error fetching available releases:', error);
      return [];
    }
  },

  // Get all projects from all dev tool sources
  async getAllProjects(options?: { tenantSlug?: string }): Promise<any[]> {
    try {
      const response = await apiClient.get<{ projects: any[] }>(
        `/api/v1/dashboard/projects/all`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data.projects;
    } catch (error) {
      console.error('Error fetching all projects:', error);
      return [];
    }
  },

  // Get cross-tool analytics
  async getCrossToolAnalytics(projectId?: string, options?: { tenantSlug?: string }): Promise<any> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') {
        params.append('project_id', projectId);
      }

      const response = await apiClient.get(
        `/api/v1/dashboard/analytics/cross-tool?${params.toString()}`,
        options?.tenantSlug ? { headers: { 'X-Tenant-Slug': options.tenantSlug } } : undefined
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching cross-tool analytics:', error);
      return null;
    }
  }
};