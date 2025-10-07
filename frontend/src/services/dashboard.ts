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

// ========== Enhanced Dashboard Interfaces ==========

export interface EnhancedDashboardStats {
  totalProjects: number;
  activeUserStories: number;
  generatedTestCases: number;
  validationProgress: number;
  highPriorityTests: number;
  aiGenerationSuccess: number;
  projectSummaries: number;
  avgAIConfidence: number;
}

export interface TestCaseTypeData {
  name: string;
  value: number;
  percentage: number;
}

export interface PriorityBreakdownData {
  priority: string;
  count: number;
  color: string;
}

export interface ValidationStatusData {
  data: Array<{
    name: string;
    value: number;
    count: number;
    color: string;
  }>;
  centerText: string;
}

export interface TimelineData {
  date: string;
  count: number;
}

export interface ModelPerformanceData {
  model: string;
  jobs: number;
  avgTime: number;
  successRate: number;
}

export interface HealthScore {
  overall: number;
  breakdown: {
    testCoverage: number;
    validationRate: number;
    aiConfidence: number;
    testQuality: number;
  };
}

export interface ActivityItem {
  type: string;
  message: string;
  timestamp: string;
  icon: string;
  color: string;
}

export interface SmartAlert {
  type: 'warning' | 'info' | 'success' | 'error';
  message: string;
  action: string | null;
  actionLink: string | null;
  priority: 'high' | 'medium' | 'low';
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
  },

  // ========== Enhanced Dashboard Methods ==========

  // Get enhanced dashboard statistics
  async getEnhancedStats(projectId?: string, releaseId?: string): Promise<EnhancedDashboardStats> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);
      if (releaseId && releaseId !== 'all') params.append('release_id', releaseId);

      const response = await apiClient.get<EnhancedDashboardStats>(
        `/api/v1/dashboard/enhanced-stats?${params.toString()}`
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching enhanced stats:', error);
      return {
        totalProjects: 0,
        activeUserStories: 0,
        generatedTestCases: 0,
        validationProgress: 0,
        highPriorityTests: 0,
        aiGenerationSuccess: 0,
        projectSummaries: 0,
        avgAIConfidence: 0
      };
    }
  },

  // Get test case type distribution
  async getTypeDistribution(projectId?: string): Promise<TestCaseTypeData[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<{ data: TestCaseTypeData[] }>(
        `/api/v1/dashboard/charts/type-distribution?${params.toString()}`
      );
      return response.data.data;
    } catch (error) {
      console.error('Error fetching type distribution:', error);
      return [];
    }
  },

  // Get test case priority breakdown
  async getPriorityBreakdown(projectId?: string): Promise<PriorityBreakdownData[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<{ data: PriorityBreakdownData[] }>(
        `/api/v1/dashboard/charts/priority-breakdown?${params.toString()}`
      );
      return response.data.data;
    } catch (error) {
      console.error('Error fetching priority breakdown:', error);
      return [];
    }
  },

  // Get validation status chart
  async getValidationStatus(projectId?: string): Promise<ValidationStatusData> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<ValidationStatusData>(
        `/api/v1/dashboard/charts/validation-status?${params.toString()}`
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching validation status:', error);
      return { data: [], centerText: '0 Pending' };
    }
  },

  // Get generation timeline
  async getGenerationTimeline(days: number = 30, projectId?: string): Promise<TimelineData[]> {
    try {
      const params = new URLSearchParams();
      params.append('days', days.toString());
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<{ data: TimelineData[] }>(
        `/api/v1/dashboard/charts/generation-timeline?${params.toString()}`
      );
      return response.data.data;
    } catch (error) {
      console.error('Error fetching generation timeline:', error);
      return [];
    }
  },

  // Get AI model performance
  async getModelPerformance(projectId?: string): Promise<ModelPerformanceData[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<{ data: ModelPerformanceData[] }>(
        `/api/v1/dashboard/charts/model-performance?${params.toString()}`
      );
      return response.data.data;
    } catch (error) {
      console.error('Error fetching model performance:', error);
      return [];
    }
  },

  // Get health score
  async getHealthScore(projectId?: string): Promise<HealthScore> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<HealthScore>(
        `/api/v1/dashboard/health-score?${params.toString()}`
      );
      return response.data;
    } catch (error) {
      console.error('Error fetching health score:', error);
      return {
        overall: 0,
        breakdown: {
          testCoverage: 0,
          validationRate: 0,
          aiConfidence: 0,
          testQuality: 0
        }
      };
    }
  },

  // Get recent activity
  async getRecentActivity(limit: number = 10, projectId?: string): Promise<ActivityItem[]> {
    try {
      const params = new URLSearchParams();
      params.append('limit', limit.toString());
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<{ data: ActivityItem[] }>(
        `/api/v1/dashboard/recent-activity?${params.toString()}`
      );
      return response.data.data;
    } catch (error) {
      console.error('Error fetching recent activity:', error);
      return [];
    }
  },

  // Get smart alerts
  async getSmartAlerts(projectId?: string): Promise<SmartAlert[]> {
    try {
      const params = new URLSearchParams();
      if (projectId && projectId !== 'all') params.append('project_id', projectId);

      const response = await apiClient.get<{ data: SmartAlert[] }>(
        `/api/v1/dashboard/smart-alerts?${params.toString()}`
      );
      return response.data.data;
    } catch (error) {
      console.error('Error fetching smart alerts:', error);
      return [];
    }
  }
};