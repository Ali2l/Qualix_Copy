import { useQuery } from '@tanstack/react-query';
import { adminDashboardService, AdminDashboardStats, TestCaseStatusData, ApprovalData, TimeSeriesData, Tenant } from '../../services/adminDashboard';

export interface AdminDashboardParams {
  tenantSlug?: string;
  projectId?: string; // 'all' for all projects
  releaseId?: string; // 'all' for all releases
}

export interface AdminDashboardResult {
  stats: AdminDashboardStats;
  charts: {
    testCaseStatus: TestCaseStatusData[];
    approvalRate: ApprovalData[];
    timeSeries: TimeSeriesData[];
  };
}

// Hook to get all tenants for dropdown
export function useAdminTenants() {
  return useQuery({
    queryKey: ['admin-tenants'],
    queryFn: (): Promise<Tenant[]> => adminDashboardService.getTenants(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes
  });
}

// Hook to get admin dashboard metrics (works with or without tenant selection)
export function useAdminDashboardMetrics(params: AdminDashboardParams) {
  const { tenantSlug, projectId, releaseId } = params || {};
  
  return useQuery({
    queryKey: ['admin-dashboard-metrics', { tenantSlug, projectId, releaseId }],
    queryFn: async (): Promise<AdminDashboardResult> => {
      const data = await adminDashboardService.getMetrics(
        tenantSlug,
        projectId === 'all' ? undefined : projectId,
        releaseId === 'all' ? undefined : releaseId
      );
      return data;
    },
    // Always enabled - when no tenant is selected, returns aggregated data
    enabled: true,
    staleTime: 60 * 1000, // 1 minute
    gcTime: 5 * 60 * 1000, // 5 minutes
  });
}

// Hook to get admin dashboard stats only (lighter weight)
export function useAdminDashboardStats(params: AdminDashboardParams) {
  const { tenantSlug, projectId, releaseId } = params || {};
  
  return useQuery({
    queryKey: ['admin-dashboard-stats', { tenantSlug, projectId, releaseId }],
    queryFn: (): Promise<AdminDashboardStats> => adminDashboardService.getStats(
      tenantSlug,
      projectId === 'all' ? undefined : projectId,
      releaseId === 'all' ? undefined : releaseId
    ),
    enabled: true,
    staleTime: 60 * 1000,
    gcTime: 5 * 60 * 1000,
  });
}

// Hook to get specific chart data
export function useAdminDashboardChartData(
  chartType: 'testCaseStatus' | 'approvalRate' | 'timeSeries',
  params: AdminDashboardParams,
  days?: number
) {
  const { tenantSlug, projectId, releaseId } = params || {};
  
  return useQuery({
    queryKey: ['admin-dashboard-chart', chartType, { tenantSlug, projectId, releaseId, days }],
    queryFn: () => adminDashboardService.getChartData(
      chartType,
      tenantSlug,
      projectId === 'all' ? undefined : projectId,
      releaseId === 'all' ? undefined : releaseId,
      days
    ),
    enabled: true,
    staleTime: 60 * 1000,
    gcTime: 5 * 60 * 1000,
  });
}

// Hook to get projects for filtering
export function useAdminDashboardProjects(tenantSlug?: string) {
  return useQuery({
    queryKey: ['admin-dashboard-projects', { tenantSlug }],
    queryFn: () => adminDashboardService.getProjects(tenantSlug),
    enabled: true,
    staleTime: 5 * 60 * 1000,
    gcTime: 10 * 60 * 1000,
  });
}

// Hook to get releases for filtering
export function useAdminDashboardReleases(tenantSlug?: string, projectId?: string) {
  return useQuery({
    queryKey: ['admin-dashboard-releases', { tenantSlug, projectId }],
    queryFn: () => adminDashboardService.getReleases(
      tenantSlug,
      projectId === 'all' ? undefined : projectId
    ),
    enabled: true,
    staleTime: 5 * 60 * 1000,
    gcTime: 10 * 60 * 1000,
  });
}
