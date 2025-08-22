import { apiClient } from './api';

// Admin Dashboard interfaces (extends regular dashboard interfaces)
export interface AdminDashboardStats {
  totalProjects: number;
  rawUserStories: number;
  cleanedUserStories: number;
  generatedTestCases: number;
  validTestCases: number;
  invalidTestCases: number;
  sprintMappings: number;
  approvalRate: number;
  // Additional admin-specific stats
  totalTenants?: number;
  activeTenants?: number;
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
          totalProjects: 0,
          rawUserStories: 0,
          cleanedUserStories: 0,
          generatedTestCases: 0,
          validTestCases: 0,
          invalidTestCases: 0,
          sprintMappings: 0,
          approvalRate: 0,
          totalTenants: 0,
          activeTenants: 0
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
        totalProjects: 0,
        rawUserStories: 0,
        cleanedUserStories: 0,
        generatedTestCases: 0,
        validTestCases: 0,
        invalidTestCases: 0,
        sprintMappings: 0,
        approvalRate: 0,
        totalTenants: 0,
        activeTenants: 0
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
  }
};
